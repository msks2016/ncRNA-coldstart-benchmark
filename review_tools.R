library(ontologyIndex)

doid <- get_ontology("data/raw/doid/doid.obo",
                     propagate_relationships = "is_a",
                     extract_tags = "everything")

# normalise text for matching: lowercase, hyphens/slashes -> space, trim
nz <- function(x) {
  x <- tolower(x)
  x <- gsub("[-/\u2013]", " ", x)
  trimws(gsub("[[:space:]]+", " ", x))
}

# term table
terms <- data.frame(id = doid$id,
                    name = unname(doid$name[doid$id]),
                    obsolete = unname(doid$obsolete[doid$id]),
                    stringsAsFactors = FALSE)
terms$norm <- nz(terms$name)

# synonym table (text + scope: EXACT / RELATED / NARROW / BROAD)
syn_tbl <- do.call(rbind, lapply(names(doid$synonym), function(id) {
  x <- doid$synonym[[id]]
  x <- x[grepl('^".*"\\s+(EXACT|RELATED|NARROW|BROAD)', x)]
  if (length(x) == 0) return(NULL)
  data.frame(id = id,
             text = sub('^"(.*)"\\s+(EXACT|RELATED|NARROW|BROAD).*$', "\\1", x),
             scope = sub('^".*"\\s+(EXACT|RELATED|NARROW|BROAD).*$', "\\1", x),
             stringsAsFactors = FALSE)
}))
syn_tbl$norm <- nz(syn_tbl$text)
syn_tbl$obsolete <- terms$obsolete[match(syn_tbl$id, terms$id)]

doid_search <- function(query, max_partial = 15) {
  q <- nz(query)
  if (!nzchar(q)) stop("empty query")
  nm <- function(ids) terms$name[match(ids, terms$id)]
  out <- list()
  i <- which(terms$norm == q & !terms$obsolete)
  if (length(i)) out$a <- data.frame(id = terms$id[i], name = terms$name[i], match = "exact name")
  j <- which(syn_tbl$norm == q & syn_tbl$scope == "EXACT" & !syn_tbl$obsolete)
  if (length(j)) out$b <- data.frame(id = syn_tbl$id[j], name = nm(syn_tbl$id[j]), match = "exact synonym")
  k <- which(syn_tbl$norm == q & syn_tbl$scope != "EXACT" & !syn_tbl$obsolete)
  if (length(k)) out$c <- data.frame(id = syn_tbl$id[k], name = nm(syn_tbl$id[k]),
                                     match = paste(tolower(syn_tbl$scope[k]), "synonym (NOT exact)"))
  p1 <- which(grepl(q, terms$norm, fixed = TRUE) & !terms$obsolete & terms$norm != q)
  p2 <- which(grepl(q, syn_tbl$norm, fixed = TRUE) & !syn_tbl$obsolete & syn_tbl$norm != q)
  part <- rbind(
    if (length(p1)) data.frame(id = terms$id[p1], name = terms$name[p1], match = "partial (name)"),
    if (length(p2)) data.frame(id = syn_tbl$id[p2], name = nm(syn_tbl$id[p2]), match = "partial (synonym)"))
  if (!is.null(part)) {
    part <- part[!duplicated(part$id), ]
    part <- head(part[order(nchar(part$name)), ], max_partial)
    out$d <- part
  }
  if (length(out) == 0) { cat("No match for:", query, "\n"); return(invisible(NULL)) }
  res <- do.call(rbind, out)
  res <- res[!duplicated(paste(res$id, res$match)), ]
  print(res, row.names = FALSE)
  invisible(res)
}

doid_show <- function(id) {
  if (!(id %in% doid$id)) { cat("ID not found:", id, "\n"); return(invisible(NULL)) }
  cat("\n", id, " | ", unname(doid$name[id]),
      if (isTRUE(unname(doid$obsolete[id]))) "  [OBSOLETE]" else "", "\n", sep = "")
  d <- doid$def[[id]]
  if (length(d)) cat("Definition: ", sub('^"(.*)".*$', "\\1", d[1]), "\n", sep = "")
  s <- syn_tbl[syn_tbl$id == id, ]
  if (nrow(s)) { cat("Synonyms:\n"); cat(paste0("  [", s$scope, "] ", s$text), "", sep = "\n") }
  x <- doid$xref[[id]]
  mesh <- x[grepl("^MESH:", x)]
  if (length(mesh)) cat("MeSH xref: ", paste(mesh, collapse = ", "), "\n", sep = "")
  pa <- doid$parents[[id]]
  cat("Parents (broader):\n")
  if (length(pa)) cat(paste0("  ", pa, " | ", unname(doid$name[pa])), "", sep = "\n") else cat("  none\n")
  ch <- doid$children[[id]]
  cat("Children (narrower): ", length(ch), "\n", sep = "")
  if (length(ch)) cat(paste0("  ", head(ch, 10), " | ", unname(doid$name[head(ch, 10)])), "", sep = "\n")
  if (length(ch) > 10) cat("  ... and", length(ch) - 10, "more\n")
  invisible(NULL)
}