library(data.table); library(Matrix)
SPLIT <- Sys.getenv('GS_SPLIT', 'disease_heldout')
SEED <- as.integer(Sys.getenv('GS_SEED', '20261112'))
FOLD <- Sys.getenv('GS_FOLD', '0')
set.seed(SEED)

# 1. Load assignments
a <- fread(sprintf('splits/v1.1/%s/assignments.csv', SPLIT))
a[, `:=`(ncrna_id = trimws(ncrna_id), disease_id = trimws(disease_id))]
a1 <- a[a[['repeat']] == 0 & as.character(a[['fold']]) == FOLD & a[['label']] == 1]
pick <- function(lbl) unique(a1[partition == lbl, .(ncrna = ncrna_id, disease = disease_id)])
S <- list(train = pick('train'), val = pick('val'), test = pick('test'))

# 2. Load entities
S$nc <- data.table(ncrna   = unique(c(S$train$ncrna, S$val$ncrna, S$test$ncrna)))
S$ds <- data.table(disease = unique(c(S$train$disease, S$val$disease, S$test$disease)))

# 3. ncRNA features
seq_feat <- fread('data/interim/ncrna_sequence_features_v2.csv')
if ('ncrna_id' %in% names(seq_feat)) setnames(seq_feat, 'ncrna_id', 'ncrna')
seq_feat[, ncrna := trimws(ncrna)]
S$nc <- merge(S$nc, seq_feat, by = 'ncrna', all.x = TRUE)
for (col in names(S$nc)[sapply(S$nc, is.numeric)]) set(S$nc, which(is.na(S$nc[[col]])), col, 0)

# 4. Disease features
dz <- a1[disease_id %in% S$ds$disease, .(mesh_tree = mesh_tree[!is.na(mesh_tree) & nzchar(mesh_tree)][1], is_cancer = as.numeric(any(disease_is_cancer %in% TRUE))), by = .(disease = disease_id)]
toks <- lapply(strsplit(ifelse(is.na(dz$mesh_tree), '', dz$mesh_tree), ';', fixed = TRUE), function(x) {
  x <- trimws(x); x <- x[nzchar(x)]
  unique(c(substr(x, 1, 3), vapply(strsplit(x, '.', fixed = TRUE), function(p) paste(p[1:min(2, length(p))], collapse = '.'), '')))
})
vocab <- names(which(table(unlist(toks[dz$disease %in% S$train$disease])) >= 20))
M <- t(vapply(toks, function(t) as.numeric(vocab %in% t), numeric(length(vocab))))
colnames(M) <- paste0('mt_', vocab)
S$ds <- merge(S$ds, data.table(disease = dz$disease, is_cancer = dz$is_cancer, M), by = 'disease', all.x = TRUE)
for (col in names(S$ds)[-1]) set(S$ds, which(is.na(S$ds[[col]])), col, 0)

# 5. Indices and Types
N <- nrow(S$nc); D <- nrow(S$ds)
nid <- setNames(seq_len(N), S$nc$ncrna); did <- setNames(seq_len(D), S$ds$disease)
to_idx <- function(x) data.table(n = unname(nid[x$ncrna]), d = unname(did[x$disease]))
tr <- to_idx(S$train); va <- to_idx(S$val); te <- to_idx(S$test)
ntype <- a1$ncrna_type[match(S$nc$ncrna, a1$ncrna_id)]; ntype[is.na(ntype)] <- 'unknown'
idx_type <- split(seq_len(N), ntype)
key <- function(p) p$n * (D + 1) + p$d
assoc_all <- unique(fread('data/processed/v1.1/associations_mesh_main_v1.csv', select = c('ncrna_id','disease_id')))
assoc_all[, n := unname(nid[ncrna_id])]; assoc_all[, d := unname(did[disease_id])]
assoc_all <- assoc_all[!is.na(n) & !is.na(d)]
known_by_d <- split(assoc_all$n, assoc_all$d)

# 6. LEAK CHECKS (Real assertions)
train_keys <- paste(tr$n, tr$d, sep = '_')
test_keys  <- paste(te$n, te$d, sep = '_')
val_keys   <- paste(va$n, va$d, sep = '_')
va <- va[!(val_keys %in% train_keys)]
val_keys <- paste(va$n, va$d, sep = '_')
stopifnot(!any(test_keys %in% train_keys))
stopifnot(!any(val_keys %in% train_keys))
if (SPLIT == 'disease_heldout') {
  stopifnot(length(intersect(unique(tr$d), unique(te$d))) == 0)
  stopifnot(length(intersect(unique(tr$d), unique(va$d))) == 0)
}
cat('✓ Leakage checks passed: no test/val edges or disease IDs in train.\n')

# 7. Standardize
stdz <- function(M) { M <- as.matrix(M); M[is.na(M)] <- 0; s <- apply(M, 2, sd); s[is.na(s) | s == 0] <- 1; unname(sweep(sweep(M, 2, colMeans(M), '-'), 2, s, '/')) }
deg_n <- tabulate(tr$n, N)
feat_cols    <- setdiff(names(S$nc), 'ncrna')
feat_cols_ds <- setdiff(names(S$ds), 'disease')
Xn <- cbind(stdz(S$nc[, ..feat_cols]), as.numeric(scale(log1p(deg_n))))
Xd <- stdz(S$ds[, ..feat_cols_ds])

# 8. Correct MRR with proper tie-breaking
average_rank <- function(target, base) {
  greater <- sum(base > target)
  equal   <- sum(base == target)
  greater + 1 + equal / 2
}
mrr_for <- function(pairs, score_fun) {
  by_d <- split(pairs$n, pairs$d)
  mean(vapply(names(by_d), function(dd) {
    s <- score_fun(as.integer(dd)); kn <- known_by_d[[dd]]
    mean(vapply(by_d[[dd]], function(t) {
      cand <- idx_type[[ntype[t]]]; cand <- cand[!(cand %in% kn)]
      if (length(cand) == 0) return(NA_real_)
      1 / average_rank(s[t], s[cand])
    }, numeric(1)), na.rm = TRUE)
  }, numeric(1)), na.rm = TRUE)
}
pop <- function(d) deg_n

# 9. Model & Training
relu   <- function(x) x * (x > 0)
addrow <- function(M, v) M + rep(v, each = nrow(M))
init_params <- function(pn, pd, H) { w <- function(fi, fo) matrix(runif(fi * fo, -1, 1) / sqrt(fi), fi, fo); list(Wns = w(pn, H), Wnn = w(pd, H), bn = numeric(H), Wds = w(pd, H), Wdn = w(pn, H), bd = numeric(H), Wa = w(3 * H, H), ba = numeric(H), wb = w(H, 1), cb = 0) }
agg <- function(e) { A <- Matrix::sparseMatrix(i = e$n, j = e$d, x = 1, dims = c(N, D)); list(Mn = as.matrix(A %*% Xd) / pmax(rowSums(A), 1), Md = as.matrix(t(A) %*% Xn) / pmax(colSums(A), 1)) }
make_batch <- function(n, d, y, g) list(Xn = Xn[n, , drop = FALSE], Mn = g$Mn[n, , drop = FALSE], Xd = Xd[d, , drop = FALSE], Md = g$Md[d, , drop = FALSE], y = y)
fwd <- function(P, b, pw, drop = 0, masks = NULL) {
  B <- nrow(b$Xn); H <- ncol(P$Wns)
  if (is.null(masks)) { mk <- function() if (drop > 0) matrix(rbinom(B * H, 1, 1 - drop) / (1 - drop), B, H) else matrix(1, B, H); masks <- list(mn = mk(), md = mk(), ma = mk()) }
  un <- addrow(b$Xn %*% P$Wns + b$Mn %*% P$Wnn, P$bn); hn <- relu(un) * masks$mn
  ud <- addrow(b$Xd %*% P$Wds + b$Md %*% P$Wdn, P$bd); hd <- relu(ud) * masks$md
  z  <- cbind(hn, hd, hn * hd); ua <- addrow(z %*% P$Wa, P$ba); a  <- relu(ua) * masks$ma
  l  <- as.numeric(a %*% P$wb) + P$cb; w  <- ifelse(b$y == 1, pw, 1)
  loss <- mean(w * (pmax(l, 0) - l * b$y + log1p(exp(-abs(l)))))
  list(loss = loss, masks = masks, c = c(masks, list(b = b, un = un, ud = ud, hn = hn, hd = hd, z = z, ua = ua, a = a, l = l, w = w)))
}
bwd <- function(P, k) {
  B <- length(k$l); H <- ncol(P$Wns)
  dl  <- matrix(k$w * (1 / (1 + exp(-k$l)) - k$b$y) / B, ncol = 1)
  dua <- (dl %*% t(P$wb)) * k$ma * (k$ua > 0); dz  <- dua %*% t(P$Wa)
  dz1 <- dz[, 1:H, drop = FALSE]; dz2 <- dz[, (H + 1):(2 * H), drop = FALSE]; dz3 <- dz[, (2 * H + 1):(3 * H), drop = FALSE]
  dun <- (dz1 + dz3 * k$hd) * k$mn * (k$un > 0); dud <- (dz2 + dz3 * k$hn) * k$md * (k$ud > 0)
  list(Wns = crossprod(k$b$Xn, dun), Wnn = crossprod(k$b$Mn, dun), bn = colSums(dun), Wds = crossprod(k$b$Xd, dud), Wdn = crossprod(k$b$Md, dud), bd = colSums(dud), Wa = crossprod(k$z, dua), ba = colSums(dua), wb = crossprod(k$a, dl), cb = sum(dl))
}
adam_init <- function(P) list(m = lapply(P, function(x) x * 0), v = lapply(P, function(x) x * 0), t = 0)
adam_step <- function(P, G, st, lr, wd, b1 = 0.9, b2 = 0.999, eps = 1e-8) { st$t <- st$t + 1; for (nm in names(P)) { g <- G[[nm]] + wd * P[[nm]]; st$m[[nm]] <- b1 * st$m[[nm]] + (1 - b1) * g; st$v[[nm]] <- b2 * st$v[[nm]] + (1 - b2) * g^2; P[[nm]] <- P[[nm]] - lr * (st$m[[nm]] / (1 - b1^st$t)) / (sqrt(st$v[[nm]] / (1 - b2^st$t)) + eps) }; list(P = P, st = st) }
make_scorer <- function(P, g) { H <- ncol(P$Wns); hn <- relu(addrow(Xn %*% P$Wns + g$Mn %*% P$Wnn, P$bn)); hd <- relu(addrow(Xd %*% P$Wds + g$Md %*% P$Wdn, P$bd)); Wa1 <- P$Wa[1:H, , drop = FALSE]; Wa2 <- P$Wa[(H + 1):(2 * H), , drop = FALSE]; Wa3 <- P$Wa[(2 * H + 1):(3 * H), , drop = FALSE]; base <- addrow(hn %*% Wa1, P$ba); function(d) { hdv <- hd[d, ]; pre <- addrow(base + hn %*% (hdv * Wa3), as.numeric(hdv %*% Wa2)); as.numeric(relu(pre) %*% P$wb) + P$cb } }
sample_neg <- function(pos) { rd <- rep(pos$d, each = 5); rt <- rep(ntype[pos$n], each = 5); nn <- integer(length(rd)); for (ty in names(idx_type)) { w <- which(rt == ty); nn[w] <- sample(idx_type[[ty]], length(w), TRUE) }; out <- data.table(n = nn, d = rd); out[!((n * (D + 1) + d) %in% known_key)] }

cfg <- list(hid = 64, p = 0.3, lr = 1e-3, wd = 1e-5, epochs = 150, patience = 10, msg_frac = 0.8, k_neg = 5, batch = 2048, eval_every = 2, val_d_max = 400)
known_key <- key(tr)
val_dis <- unique(va$d); if (length(val_dis) > cfg$val_d_max) val_dis <- sample(val_dis, cfg$val_d_max); va_s <- va[d %in% val_dis]
val_pop <- mrr_for(va_s, pop)
g_full <- agg(tr); P <- init_params(ncol(Xn), ncol(Xd), cfg$hid); st <- adam_init(P)
best <- -Inf; best_ep <- 0; bad <- 0; best_P <- P
for (ep in seq_len(cfg$epochs)) {
  in_msg <- runif(nrow(tr)) < cfg$msg_frac; g <- agg(tr[in_msg]); pos <- tr[!in_msg]
  Pm <- rbind(pos[, .(n, d, y = 1)], sample_neg(pos)[, .(n, d, y = 0)]); Pm <- Pm[sample(.N)]
  for (idx in split(seq_len(nrow(Pm)), ceiling(seq_len(nrow(Pm)) / cfg$batch))) {
    b <- make_batch(Pm$n[idx], Pm$d[idx], Pm$y[idx], g); f <- fwd(P, b, pw = cfg$k_neg, drop = cfg$p)
    out <- adam_step(P, bwd(P, f$c), st, cfg$lr, cfg$wd); P <- out$P; st <- out$st
  }
  if (ep %% cfg$eval_every == 0) {
    v <- mrr_for(va_s, make_scorer(P, g_full))
    if (v > best) { best <- v; best_ep <- ep; bad <- 0; best_P <- P } else bad <- bad + 1
    if (bad >= cfg$patience) break
  }
}

# 10. Final Evaluation and Saving
sc <- make_scorer(best_P, g_full)
test_mrr <- mrr_for(te, sc); test_pop <- mrr_for(te, pop)
res <- data.table(split = SPLIT, model = 'GraphSAGE_MLP_pureR', test_mrr, test_pop, val_pop = val_pop, best_val = best, best_ep, seed = SEED, cfg = paste(names(cfg), unlist(cfg), sep = '=', collapse = ';'))
fwrite(res, sprintf('data/processed/v1.1/r_graphsage_%s_fold%s_seed%d.csv', SPLIT, FOLD, SEED))

# 11. Per-disease predictions and CI (Seeded)
calc_per_disease_mrr <- function(pairs, score_fun) { unique_d <- unique(pairs$d); sapply(unique_d, function(dd) { test_ns <- pairs$n[pairs$d == dd]; s <- score_fun(dd); kn <- known_by_d[[as.character(dd)]]; ranks <- sapply(test_ns, function(t) { cand <- idx_type[[ntype[t]]]; cand <- cand[!(cand %in% kn)]; if (length(cand) == 0) return(NA_real_); 1 / average_rank(s[t], s[cand]) }); mean(ranks, na.rm = TRUE) }) }
mrr_pop_per_d <- calc_per_disease_mrr(te, pop)
mrr_sage_per_d <- calc_per_disease_mrr(te, sc)
per_dis_df <- data.frame(disease = unique(te$d), popularity = mrr_pop_per_d, graphsage = mrr_sage_per_d)
fwrite(per_dis_df, sprintf('data/processed/v1.1/graphsage_per_disease_%s_fold%s_seed%d.csv', SPLIT, FOLD, SEED))

diff <- per_dis_df$graphsage - per_dis_df$popularity
BOOT_SEED <- 20261112
set.seed(BOOT_SEED)
boot_diff <- replicate(1000, mean(sample(diff, length(diff), replace = TRUE)))
ci <- quantile(boot_diff, c(0.025, 0.975))
cat('Mean paired difference:', mean(diff), '\n')
cat('95% Bootstrap CI:', ci[1], 'to', ci[2], '\n')

# 12. Real Leak Log
log_lines <- c(
  'GraphSAGE Leakage Check Log',
  '==========================',
  paste('Split:', SPLIT),
  paste('Test edges absent from graph:', !any(test_keys %in% train_keys)),
  paste('Test disease IDs absent from training:', length(intersect(unique(tr$d), unique(te$d))) == 0)
)
writeLines(log_lines, sprintf('data/processed/v1.1/graphsage_leak_check_log_%s_seed%d.txt', SPLIT, SEED))
