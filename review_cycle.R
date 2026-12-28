source("review_batch.R")

cur <- list(sheet = "precision_99", row = NA)

# Shows the next unreviewed row, already searched, with numbered candidates
nxt <- function(sheet = cur$sheet) {
  df <- load_sheet(sheet)
  todo <- which(is.na(df$human_decision))
  if (!length(todo)) { cat("All rows done.\n"); return(invisible(NULL)) }
  cur$sheet <<- sheet
  cur$row   <<- todo[1]
  show_batch(sheet, n = 1)
}

# Read the full entry of candidate number k for the current row
ins <- function(k) inspect(cur$sheet, cur$row, k)

# Save candidate number k as your mapping for the current row
mapit <- function(k, relation, conf = NA, note = NA) {
  pick(cur$sheet, cur$row, k, relation = relation, conf = conf, note = note)
}

# Save "unmapped" or "ambiguous" for the current row (note required)
other <- function(decision, note, conf = NA) {
  save_decision(cur$sheet, cur$row, decision, conf = conf, note = note)
}