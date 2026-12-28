copy_precision_to_mapped <- function() {
  p <- load_sheet("precision_99")
  m <- load_sheet("mapped_757")
  p <- p[!is.na(p$human_decision), ]
  idx <- match(m$raw_disease_name, p$raw_disease_name)
  hit <- which(!is.na(idx) & is.na(m$human_decision))
  for (r in hit) {
    pr <- p[idx[r], ]
    rel <- NA_character_
    if (!is.na(pr$human_notes)) {
      mm <- regmatches(pr$human_notes, regexpr("rel=[a-z]+", pr$human_notes))
      if (length(mm) == 1) rel <- sub("rel=", "", mm)
    }
    m$human_decision[r] <- pr$human_decision
    m$human_doid[r]     <- pr$human_doid
    m$human_relation[r] <- rel
    m$human_notes[r]    <- paste0("copied from precision_99",
                                  if (!is.na(pr$human_notes)) paste0("; ", pr$human_notes) else "")
    m$reviewer_id[r]    <- pr$reviewer_id
    m$reviewed_at[r]    <- pr$reviewed_at
  }
  path <- file.path(ret_dir, "mapped_757.csv")
  file.copy(path, paste0(path, ".bak"), overwrite = TRUE)
  write.csv(m, path, row.names = FALSE, na = "", fileEncoding = "UTF-8")
  cat("Copied", length(hit), "decisions from precision_99 into mapped_757
")
}
