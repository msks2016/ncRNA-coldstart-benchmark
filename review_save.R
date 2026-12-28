source("review_tools.R")

reviewer_id <- "MOHAMMAD SHAHINUR KARIM"          # <- replace, e.g. "AB"
if (reviewer_id == "YOUR_INITIALS") stop("Set reviewer_id first")

ret_dir <- "data/curation/human_review_return/reviewer_A"

load_sheet <- function(sheet) {
  read.csv(file.path(ret_dir, paste0(sheet, ".csv")), stringsAsFactors = FALSE,
           check.names = FALSE, fileEncoding = "UTF-8", na.strings = c("", "NA"))
}

# Shows the next row you have not reviewed yet
next_item <- function(sheet) {
  df <- load_sheet(sheet)
  todo <- which(is.na(df$human_decision))
  cat(sprintf("%s: %d of %d done\n", sheet, nrow(df) - length(todo), nrow(df)))
  if (!length(todo)) { cat("All rows done.\n"); return(invisible(NULL)) }
  i <- todo[1]
  cat(sprintf("\nROW %d\n  string : %s\n", i, df$raw_disease_name[i]))
  if ("primary_source" %in% names(df)) cat("  source :", df$primary_source[i], "\n")
  if ("n_records_total" %in% names(df)) cat("  records:", df$n_records_total[i], "\n")
  invisible(i)
}

# Saves one decision (you can re-run it on the same row to correct it)
save_decision <- function(sheet, row, decision, doid_id = NA, relation = NA,
                          conf = NA, note = NA) {
  if (!sheet %in% c("precision_99", "mapped_757", "unmapped_208", "tail_919", "auto_839", "auto_839_sample20", "auto_839_prefilled"))
    stop("This function does not handle that sheet yet.")
  decision <- tolower(decision)
  if (!decision %in% c("mapped", "ambiguous", "unmapped"))
    stop("decision must be mapped, ambiguous or unmapped")
  df <- load_sheet(sheet)
  if (row < 1 || row > nrow(df)) stop("row out of range")
  
  if (decision == "mapped") {
    if (is.na(doid_id)) stop("mapped needs a DOID, e.g. doid_id = 'DOID:2841'")
    if (!doid_id %in% terms$id[!terms$obsolete]) stop("DOID not found or obsolete: ", doid_id)
    if (!relation %in% c("exact", "synonym", "broader", "narrower"))
      stop("relation must be exact, synonym, broader or narrower")
  } else if (is.na(note)) {
    stop("ambiguous/unmapped needs a one-line note")
  }
  
  has_rel_col <- "human_relation" %in% names(df)
  parts <- c(if (!is.na(conf)) paste0("conf=", conf),
             if (decision == "mapped" && !has_rel_col) paste0("rel=", relation),
             if (!is.na(note)) note)
  notes_text <- if (length(parts)) paste(parts, collapse = "; ") else NA
  
  df$human_decision[row] <- decision
  df$human_doid[row]     <- if (decision == "mapped") doid_id else NA
  if (has_rel_col) df$human_relation[row] <- if (decision == "mapped") relation else NA
  df$human_notes[row]    <- notes_text
  df$reviewer_id[row]    <- reviewer_id
  df$reviewed_at[row]    <- format(Sys.Date(), "%Y-%m-%d")
  
  path <- file.path(ret_dir, paste0(sheet, ".csv"))
  file.copy(path, paste0(path, ".bak"), overwrite = TRUE)   # keeps the previous version
  write.csv(df, path, row.names = FALSE, na = "", fileEncoding = "UTF-8")
  
  cat(sprintf("Saved row %d: %s -> %s %s\n", row, df$raw_disease_name[row], decision,
              if (decision == "mapped") paste0(doid_id, " (", terms$name[match(doid_id, terms$id)], ")") else ""))
}
