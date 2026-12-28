source("review_cycle.R")
source("review_patch.R")

rel_map <- c(e = "exact", s = "synonym", b = "broader", n = "narrower")
get_rel <- function(x) {
  r <- unname(rel_map[tolower(x)])
  if (length(r) == 0 || is.na(r)) stop("relation must be e, s, b or n")
  r
}
get_conf <- function(x) {
  cf <- suppressWarnings(as.integer(x))
  if (length(cf) == 0 || is.na(cf) || !(cf %in% 1:3)) stop("confidence must be 1, 2 or 3")
  cf
}

help_text <- function() cat(
  "Commands (type one, press Enter):
  i K              inspect candidate K
  m K R C          map candidate K. R: e=exact name, s=synonym, b=broader, n=narrower. C: confidence 1-3
  d DOID:xxxx R C  map a DOID you found yourself (R and C as above)
  u C reason       unmapped, confidence C, one-line reason
  a C reason       ambiguous, confidence C, one-line reason
  s text           search the ontology with your own wording
  h                show this help
  q                quit (everything is already saved)\n")

review_loop <- function(sheet = "precision_99") {
  if (!interactive()) stop("Run this from the RStudio console.")
  help_text()
  repeat {
    df <- load_sheet(sheet)
    todo <- which(is.na(df$human_decision))
    if (!length(todo)) { cat("\nAll rows done in", sheet, "\n"); return(invisible(NULL)) }
    cur$sheet <<- sheet
    cur$row   <<- todo[1]
    cat(sprintf("\n[%s: %d of %d done]\n", sheet, nrow(df) - length(todo), nrow(df)))
    show_batch(sheet, n = 1)
    saved <- FALSE
    while (!saved) {
      line <- trimws(readline("> "))
      if (!nzchar(line)) next
      tk  <- strsplit(line, "\\s+")[[1]]
      cmd <- tolower(tk[1])
      if (cmd == "q") { cat("Stopped. Everything so far is saved.\n"); return(invisible(NULL)) }
      saved <- tryCatch({
        if (cmd == "h") { help_text(); FALSE }
        else if (cmd == "i") { ins(as.integer(tk[2])); FALSE }
        else if (cmd == "s") { doid_search(paste(tk[-1], collapse = " ")); FALSE }
        else if (cmd == "m") {
          mapit(as.integer(tk[2]), get_rel(tk[3]), conf = get_conf(tk[4])); TRUE
        } else if (cmd == "d") {
          save_decision(sheet, cur$row, "mapped", doid_id = tk[2],
                        relation = get_rel(tk[3]), conf = get_conf(tk[4])); TRUE
        } else if (cmd %in% c("u", "a")) {
          note <- paste(tk[-(1:2)], collapse = " ")
          if (!nzchar(note)) stop("a one-line reason is required")
          other(if (cmd == "u") "unmapped" else "ambiguous", note, conf = get_conf(tk[2])); TRUE
        } else { cat("Unknown command. Type h for help.\n"); FALSE }
      }, error = function(e) { cat("Not saved:", conditionMessage(e), "\n"); FALSE })
    }
  }
}

progress <- function() {
  for (s in c("precision_99", "blockers_16", "cancer_55", "mapped_757",
              "unmapped_208", "tail_919", "auto_839")) {
    df <- load_sheet(s)
    cat(sprintf("%-14s %4d / %4d done\n", s, sum(!is.na(df$human_decision)), nrow(df)))
  }
}

check_sheet <- function(sheet) {
  df <- load_sheet(sheet)
  cat(sprintf("%s: %d rows, %d decided\n", sheet, nrow(df), sum(!is.na(df$human_decision))))
  print(table(df$human_decision, useNA = "ifany"))
  m <- which(df$human_decision == "mapped")
  cat("mapped with invalid DOID:", sum(!(df$human_doid[m] %in% terms$id[!terms$obsolete])), "\n")
  cat("ambiguous/unmapped without note:",
      sum(df$human_decision %in% c("ambiguous", "unmapped") & is.na(df$human_notes), na.rm = TRUE), "\n")
  cat("decided rows missing reviewer_id or date:",
      sum(!is.na(df$human_decision) & (is.na(df$reviewer_id) | is.na(df$reviewed_at))), "\n")
  invisible(NULL)
}

backup_all <- function() {
  b <- paste0("data/curation/human_review_return/backup_", format(Sys.time(), "%Y%m%d_%H%M"))
  dir.create(b, recursive = TRUE)
  file.copy(list.files(ret_dir, pattern = "\\.csv$", full.names = TRUE), b)
  cat("Backed up to", b, "\n")
}


