source("review_save.R")

cand_store <- list()

# Shows the next n unreviewed rows, each with numbered DOID candidates
show_batch <- function(sheet, n = 5, max_partial = 5) {
  df <- load_sheet(sheet)
  todo <- head(which(is.na(df$human_decision)), n)
  cat(sprintf("%s: %d of %d done\n", sheet, sum(!is.na(df$human_decision)), nrow(df)))
  if (!length(todo)) { cat("All rows done.\n"); return(invisible(NULL)) }
  for (i in todo) {
    cat("\n==============================\n")
    cat(sprintf("ROW %d | %s", i, df$raw_disease_name[i]))
    if ("primary_source" %in% names(df)) cat(" | source:", df$primary_source[i])
    if ("n_records_total" %in% names(df)) cat(" | records:", df$n_records_total[i])
    cat("\n")
    res <- NULL
    invisible(capture.output(res <- doid_search(df$raw_disease_name[i], max_partial)))
    if (is.null(res) || nrow(res) == 0) {
      cat("  (no candidates found by search)\n")
      cand_store[[paste(sheet, i)]] <<- NULL
    } else {
      res <- res[!duplicated(res$id), ]     # keeps the strongest match per ID
      res$k <- seq_len(nrow(res))
      cand_store[[paste(sheet, i)]] <<- res
      print(res[, c("k", "id", "name", "match")], row.names = FALSE)
    }
  }
  invisible(NULL)
}

# Read the full entry (definition, synonyms, parents) of candidate number k
inspect <- function(sheet, row, k) {
  res <- cand_store[[paste(sheet, row)]]
  if (is.null(res)) stop("No candidates stored for that row. Run show_batch() first.")
  doid_show(res$id[k])
}

# Save candidate number k as your mapping
pick <- function(sheet, row, k, relation, conf = NA, note = NA) {
  res <- cand_store[[paste(sheet, row)]]
  if (is.null(res)) stop("No candidates stored for that row. Run show_batch() first.")
  if (k < 1 || k > nrow(res)) stop("k is out of range")
  save_decision(sheet, row, "mapped", doid_id = res$id[k],
                relation = relation, conf = conf, note = note)
}