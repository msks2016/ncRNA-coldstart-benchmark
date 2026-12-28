name_variants <- function(s) {
  v <- s
  if (grepl(",", s, fixed = TRUE)) {
    parts <- trimws(strsplit(s, ",", fixed = TRUE)[[1]])
    parts <- parts[nzchar(parts)]
    v <- c(v, paste(rev(parts), collapse = " "), paste(parts, collapse = " "))
  }
  base <- v
  for (b in base) {
    if (grepl("neoplasms?", b, ignore.case = TRUE)) {
      v <- c(v, gsub("neoplasms?", "cancer", b, ignore.case = TRUE),
                gsub("neoplasms?", "carcinoma", b, ignore.case = TRUE))
    }
    if (grepl("[A-Za-z]{4,}s$", b) && !grepl("(ss|us|is)$", b, ignore.case = TRUE)) {
      v <- c(v, sub("s$", "", b))
    }
  }
  unique(v)
}
stem_candidates <- function(s, max_each = 6) {
  w <- unique(tolower(unlist(strsplit(s, "[^A-Za-z]+"))))
  w <- w[nchar(w) >= 6 & !(w %in% c("disease", "diseases", "syndrome", "disorder",
                                    "disorders", "neoplasm", "neoplasms"))]
  out <- NULL
  for (x in w) {
    st <- substr(x, 1, nchar(x) - 3)
    r1 <- NULL
    invisible(capture.output(r1 <- doid_search(st, max_each)))
    if (!is.null(r1) && nrow(r1) > 0) {
      r1$match <- paste0(r1$match, " [stem: ", st, "]")
      out <- rbind(out, r1)
    }
  }
  out
}
show_batch <- function(sheet, n = 5, max_partial = 5) {
  df <- load_sheet(sheet)
  todo <- head(which(is.na(df$human_decision)), n)
  cat(sprintf("%s: %d of %d done\n", sheet, sum(!is.na(df$human_decision)), nrow(df)))
  if (!length(todo)) { cat("All rows done.\n"); return(invisible(NULL)) }
  for (i in todo) {
    s <- df$raw_disease_name[i]
    cat("\n==============================\n")
    cat(sprintf("ROW %d | %s", i, s))
    if ("primary_source" %in% names(df)) cat(" | source:", df$primary_source[i])
    if ("n_records_total" %in% names(df)) cat(" | records:", df$n_records_total[i])
    cat("\n")
    res <- NULL
    for (v in name_variants(s)) {
      r1 <- NULL
      invisible(capture.output(r1 <- doid_search(v, max_partial)))
      if (!is.null(r1) && nrow(r1) > 0) {
        if (v != s) r1$match <- paste0(r1$match, " [searched as: ", v, "]")
        res <- rbind(res, r1)
      }
    }
    if (is.null(res) || nrow(res) == 0) {
      res <- stem_candidates(s)
      if (!is.null(res) && nrow(res) > 0) cat("  (no direct hit; stem leads only)\n")
    }
    if (is.null(res) || nrow(res) == 0) {
      cat("  (no candidates found by search)\n")
      cand_store[[paste(sheet, i)]] <<- NULL
    } else {
      rank <- ifelse(grepl("^exact name", res$match), 1,
              ifelse(grepl("^exact synonym", res$match), 2,
              ifelse(grepl("NOT exact", res$match), 3, 4)))
      res <- res[order(rank), ]
      res <- res[!duplicated(res$id), ]
      res <- head(res, 12)
      res$k <- seq_len(nrow(res))
      cand_store[[paste(sheet, i)]] <<- res
      print(res[, c("k", "id", "name", "match")], row.names = FALSE)
    }
  }
  invisible(NULL)
}
