# Retry the failed evaluation step in R.
#
# Purpose: reproduce the type-matched popularity baseline, the average-rank tie
# rule, the random-ranking MRR, and rank-1/rank-32 matrix completion on the
# same v1.1 split. This checks whether the failure is in the metric/evaluation
# or in the model. R is not used to train GraphSAGE.

suppressPackageStartupMessages(library(data.table))

root <- normalizePath(".")
assoc <- fread(file.path(root, "data/processed/v1.1/associations_mesh_main_v1.csv"),
               select = c("ncrna_id", "ncrna_type", "disease_id"),
               colClasses = "character")
assoc <- unique(assoc)

ncrnas <- sort(unique(assoc$ncrna_id))
diseases <- sort(unique(assoc$disease_id))
type_of <- setNames(assoc$ncrna_type, assoc$ncrna_id)[ncrnas]
universe <- split(ncrnas, type_of)
known <- split(assoc$ncrna_id, assoc$disease_id)

average_rank <- function(target, base) {
  greater <- sum(base > target)
  equal <- sum(base == target)
  greater + 1 + equal / 2
}

harmonic_mrr <- function(n) sum(1 / seq_len(n)) / n

evaluate_scores <- function(split_file, score_fun, label) {
  split <- fread(file.path(root, split_file), colClasses = "character")
  split <- split[`repeat` == "0" & fold == "0"]
  train <- unique(split[partition == "train", .(disease_id, ncrna_id, ncrna_type)])
  test <- unique(split[partition == "test", .(disease_id, ncrna_id, ncrna_type)])
  deg <- train[, .N, by = ncrna_id]
  degree <- setNames(deg$N, deg$ncrna_id)
  train_diseases <- unique(train$disease_id)
  per <- list(); total <- 0; chance <- numeric(0)
  for (d in unique(test$disease_id)) {
    g <- test[disease_id == d]
    t <- g$ncrna_type[1]
    cand <- setdiff(universe[[t]], known[[d]])
    if (length(cand) == 0) next
    scores <- score_fun(d, cand, g$ncrna_id, degree, train_diseases)
    if (is.null(scores)) next
    base <- scores$base; target_scores <- scores$target
    vals <- numeric(nrow(g)); ch <- numeric(nrow(g))
    for (i in seq_len(nrow(g))) {
      r <- average_rank(target_scores[i], base)
      vals[i] <- 1 / r
      ch[i] <- harmonic_mrr(length(base) + 1)
    }
    per[[d]] <- mean(vals); total <- total + nrow(g); chance <- c(chance, ch)
  }
  data.table(split = label, task = "popularity", test_pairs = total,
             test_diseases = length(per), macro_mrr = mean(unlist(per)),
             random_mrr = mean(chance))
}

pop_score <- function(d, cand, target_ids, degree, train_diseases) {
  list(base = ifelse(is.na(degree[cand]), 0, degree[cand]),
       target = ifelse(is.na(degree[target_ids]), 0, degree[target_ids]))
}

matrix_score <- function(rank, M, n_index, d_index) {
  s <- svd(M, nu = rank, nv = rank)
  recon <- s$u %*% diag(s$d[seq_len(rank)], nrow = rank) %*% t(s$v)
  function(d, cand, degree, train_diseases) {
    if (!(d %in% colnames(M))) return(NULL)
    list(base = recon[match(cand, n_index), match(d, d_index)],
         target = recon[match(d, n_index), match(d, d_index)])
  }
}

run_matrix <- function(split_file, label, rank) {
  split <- fread(file.path(root, split_file), colClasses = "character")
  split <- split[`repeat` == "0" & fold == "0"]
  train <- unique(split[partition == "train", .(disease_id, ncrna_id)])
  test <- unique(split[partition == "test", .(disease_id, ncrna_id, ncrna_type)])
  M <- matrix(0, nrow = length(ncrnas), ncol = length(diseases),
              dimnames = list(ncrnas, diseases))
  M[cbind(match(train$ncrna_id, ncrnas), match(train$disease_id, diseases))] <- 1
  train_diseases <- unique(train$disease_id)
  deg <- train[, .N, by = ncrna_id]; degree <- setNames(deg$N, deg$ncrna_id)
  # keep only train columns for SVD; cold diseases are unsupported
  M <- M[, train_diseases, drop = FALSE]
  s <- svd(M, nu = rank, nv = rank)
  recon <- s$u %*% diag(s$d[seq_len(rank)], nrow = rank) %*% t(s$v)
  colnames(recon) <- train_diseases
  per <- list(); total <- 0
  for (d in unique(test$disease_id)) {
    if (!(d %in% train_diseases)) next
    g <- test[disease_id == d]; t <- g$ncrna_type[1]
    cand <- setdiff(universe[[t]], known[[d]])
    if (length(cand) == 0) next
    base <- recon[match(cand, ncrnas), match(d, train_diseases)]
    vals <- numeric(nrow(g))
    for (i in seq_len(nrow(g))) {
      target <- recon[match(g$ncrna_id[i], ncrnas), match(d, train_diseases)]
      vals[i] <- 1 / average_rank(target, base)
    }
    per[[d]] <- mean(vals); total <- total + nrow(g)
  }
  data.table(split = label, task = paste0("matrix_rank", rank), test_pairs = total,
             test_diseases = length(per), macro_mrr = mean(unlist(per)), random_mrr = NA_real_)
}

pop_random <- evaluate_scores("splits/v1.1/random/assignments.csv", pop_score, "random")
pop_cold <- evaluate_scores("splits/v1.1/disease_heldout/assignments.csv", pop_score, "disease_heldout")
mc1 <- run_matrix("splits/v1.1/random/assignments.csv", "random", 1)
mc32 <- run_matrix("splits/v1.1/random/assignments.csv", "random", 32)
mc_cold <- run_matrix("splits/v1.1/disease_heldout/assignments.csv", "disease_heldout", 1)

out <- rbind(pop_random, pop_cold, mc1, mc32, mc_cold, fill = TRUE)
fwrite(out, file.path(root, "data/processed/v1.1/r_failed_step_check.csv"))
print(out)
