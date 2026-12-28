source("review_loop.R")

ask <- function() trimws(readline("> "))

write_fields <- function(sheet, row, fields) {
  df <- load_sheet(sheet)
  for (nm in names(fields)) df[[nm]][row] <- fields[[nm]]
  df$reviewer_id[row] <- reviewer_id
  df$reviewed_at[row] <- format(Sys.Date(), "%Y-%m-%d")
  path <- file.path(ret_dir, paste0(sheet, ".csv"))
  file.copy(path, paste0(path, ".bak"), overwrite = TRUE)
  write.csv(df, path, row.names = FALSE, na = "", fileEncoding = "UTF-8")
}

lab_cancer <- c(ca = "cancer", nc = "not_cancer", na = "not_applicable")
lab_sens   <- c(ne = "neoplasm", nn = "not_neoplasm", na = "not_applicable")
get_lab <- function(code, map) {
  x <- unname(map[tolower(code)])
  if (length(x) == 0 || is.na(x)) stop("label must be one of: ", paste(names(map), collapse = ", "))
  x
}
need_doid <- function(id) {
  if (is.na(id) || !(id %in% terms$id[!terms$obsolete])) stop("DOID not found or obsolete: ", id)
}

cands_for <- function(s, extra_ids = character()) {
  res <- NULL
  for (v in name_variants(s)) {
    r1 <- NULL
    invisible(capture.output(r1 <- doid_search(v, 5)))
    if (!is.null(r1) && nrow(r1) > 0) {
      if (v != s) r1$match <- paste0(r1$match, " [searched as: ", v, "]")
      res <- rbind(res, r1)
    }
  }
  if (is.null(res) || nrow(res) == 0) res <- stem_candidates(s)
  if (length(extra_ids)) {
    ex <- data.frame(id = extra_ids, name = terms$name[match(extra_ids, terms$id)],
                     match = "listed in sheet", stringsAsFactors = FALSE)
    res <- rbind(ex, res)
  }
  if (is.null(res) || nrow(res) == 0) return(NULL)
  rank <- ifelse(grepl("^listed", res$match), 0,
                 ifelse(grepl("^exact name", res$match), 1,
                        ifelse(grepl("^exact synonym", res$match), 2,
                               ifelse(grepl("NOT exact", res$match), 3, 4))))
  res <- res[order(rank), ]
  res <- res[!duplicated(res$id), ]
  res <- head(res, 12)
  res$k <- seq_len(nrow(res))
  res
}

show_cands <- function(cands) {
  if (is.null(cands)) cat("  (no candidates found by search)\n")
  else print(cands[, c("k", "id", "name", "match")], row.names = FALSE)
}

# handles i K / x DOID / s text; returns TRUE if it handled the command
nav_cmd <- function(tk, cands) {
  cmd <- tolower(tk[1])
  if (cmd == "i") {
    k <- suppressWarnings(as.integer(tk[2]))
    if (is.null(cands) || is.na(k) || k < 1 || k > nrow(cands)) stop("no such candidate number")
    doid_show(cands$id[k]); return(TRUE)
  }
  if (cmd == "x") { doid_show(tk[2]); return(TRUE) }
  if (cmd == "s") { doid_search(paste(tk[-1], collapse = " ")); return(TRUE) }
  FALSE
}

# ---------------- blockers_16 ----------------
blockers_help <- function() cat(
  "Commands:
  i K / x DOID:xxxx / s text      inspect candidate K / any DOID / search your own wording
  m K R C        map candidate K (R: e s b n, C: 1-3)       e.g.  m 1 e 3
  d DOID:xxxx R C  map a DOID you found                      e.g.  d DOID:2841 s 2
  u C reason     unmapped      a C reason   ambiguous
  c L            cancer label: ca = cancer, nc = not_cancer, na = not_applicable
  h = help, q = quit (everything is saved)\n")

blockers_loop <- function() {
  sheet <- "blockers_16"
  blockers_help()
  repeat {
    df <- load_sheet(sheet)
    todo <- which(is.na(df$human_decision) | is.na(df$human_cancer_label))
    if (!length(todo)) { cat("\nAll blocker rows done.\n"); return(invisible(NULL)) }
    i <- todo[1]
    cat(sprintf("\n[blockers: %d of %d fully done]\n", nrow(df) - length(todo), nrow(df)))
    cat("==============================\n")
    cat(sprintf("ROW %d | %s | type: %s | records: %s\n", i, df$raw_disease_name[i],
                df$blocker_type[i], df$n_records_total[i]))
    cat("Problem described in the sheet:", df$issue[i], "\n")
    cd <- df$candidate_doids[i]
    listed <- if (is.na(cd)) character() else unique(regmatches(cd, gregexpr("DOID:[0-9]+", cd))[[1]])
    cands <- cands_for(df$raw_disease_name[i], listed)
    show_cands(cands)
    step <- if (is.na(df$human_decision[i])) "decision" else "label"
    while (step != "done") {
      cat(if (step == "decision") "[decision]" else "[cancer label]")
      line <- ask()
      if (!nzchar(line)) next
      tk <- strsplit(line, "\\s+")[[1]]; cmd <- tolower(tk[1])
      if (cmd == "q") { cat("Stopped. Everything so far is saved.\n"); return(invisible(NULL)) }
      ok <- tryCatch({
        if (cmd == "h") { blockers_help() }
        else if (nav_cmd(tk, cands)) { }
        else if (cmd %in% c("m", "d") && step == "decision") {
          if (cmd == "m") {
            k <- suppressWarnings(as.integer(tk[2]))
            if (is.null(cands) || is.na(k) || k < 1 || k > nrow(cands)) stop("no such candidate number")
            id <- cands$id[k]; rel <- get_rel(tk[3]); cf <- get_conf(tk[4])
          } else { id <- tk[2]; rel <- get_rel(tk[3]); cf <- get_conf(tk[4]) }
          need_doid(id)
          write_fields(sheet, i, list(human_decision = "mapped", human_doid = id,
                                      human_relation = rel, human_notes = paste0("conf=", cf)))
          cat("Saved decision: mapped ->", id, "\n"); step <- "label"
        } else if (cmd %in% c("u", "a") && step == "decision") {
          cf <- get_conf(tk[2]); note <- paste(tk[-(1:2)], collapse = " ")
          if (!nzchar(note)) stop("a one-line reason is required")
          write_fields(sheet, i, list(human_decision = if (cmd == "u") "unmapped" else "ambiguous",
                                      human_doid = NA, human_relation = NA,
                                      human_notes = paste0("conf=", cf, "; ", note)))
          cat("Saved decision.\n"); step <- "label"
        } else if (cmd == "c" && step == "label") {
          write_fields(sheet, i, list(human_cancer_label = get_lab(tk[2], lab_cancer)))
          cat("Saved cancer label.\n"); step <- "done"
        } else cat("Not valid at this stage. Type h for help.\n")
        TRUE
      }, error = function(e) { cat("Not saved:", conditionMessage(e), "\n"); FALSE })
    }
  }
}

# ---------------- cancer_55 ----------------
cancer_help <- function() cat(
  "Stage 1 (labels, you only see the string):
  c L S     L = cancer label: ca cancer | nc not_cancer | na not_applicable
            S = sensitivity label: ne neoplasm | nn not_neoplasm | na not_applicable
            e.g.  c nc ne
  i K / x DOID:xxxx / s text   look things up
Stage 2 (the sheet's listed DOID is shown):
  ok C [note]          the listed DOID is an acceptable mapping
  fix C DOID:xxxx note a better DOID exists (your DOID is written into the note)
  no C note            no acceptable DOID    am C note   ambiguous
  h = help, q = quit (everything is saved)\n")

cancer_loop <- function() {
  sheet <- "cancer_55"
  cancer_help()
  repeat {
    df <- load_sheet(sheet)
    todo <- which(is.na(df$human_decision))
    if (!length(todo)) { cat("\nAll cancer rows done.\n"); return(invisible(NULL)) }
    i <- todo[1]
    cat(sprintf("\n[cancer_55: %d of %d done]\n", nrow(df) - length(todo), nrow(df)))
    cat("==============================\n")
    cat(sprintf("ROW %d | %s\n", i, df$raw_disease_name[i]))
    cands <- cands_for(df$raw_disease_name[i])
    show_cands(cands)
    step <- "labels"
    while (step != "done") {
      if (step == "labels2") {
        step <- "decision"
        fd <- df$final_doid[i]
        cat("\n--- Stage 2 ---\nDOID listed in the sheet for this string:",
            if (is.na(fd)) "(none)" else fd, "\n")
        if (!is.na(fd)) doid_show(fd)
      }
      cat(if (step == "labels") "[labels]" else "[decision]")
      line <- ask()
      if (!nzchar(line)) next
      tk <- strsplit(line, "\\s+")[[1]]; cmd <- tolower(tk[1])
      if (cmd == "q") { cat("Stopped. Everything so far is saved.\n"); return(invisible(NULL)) }
      ok <- tryCatch({
        if (cmd == "h") { cancer_help() }
        else if (nav_cmd(tk, cands)) { }
        else if (cmd == "c" && step == "labels") {
          write_fields(sheet, i, list(human_cancer_label = get_lab(tk[2], lab_cancer),
                                      human_sensitivity_label = get_lab(tk[3], lab_sens)))
          cat("Saved labels.\n"); step <- "labels2"
        } else if (cmd %in% c("ok", "fix", "no", "am") && step == "decision") {
          cf <- get_conf(tk[2])
          if (cmd == "ok") {
            note <- paste(tk[-(1:2)], collapse = " ")
          } else if (cmd == "fix") {
            need_doid(tk[3])
            note <- paste0("better DOID: ", tk[3], "; ", paste(tk[-(1:3)], collapse = " "))
          } else {
            note <- paste(tk[-(1:2)], collapse = " ")
            if (!nzchar(note)) stop("a one-line reason is required")
          }
          dec <- c(ok = "confirm", fix = "correct", no = "reject", am = "ambiguous")[[cmd]]
          write_fields(sheet, i, list(human_decision = dec,
                                      human_notes = trimws(paste0("conf=", cf, "; ", note), whitespace = "[ ;]")))
          cat("Saved decision.\n"); step <- "done"
        } else cat("Not valid at this stage. Type h for help.\n")
        TRUE
      }, error = function(e) { cat("Not saved:", conditionMessage(e), "\n"); FALSE })
    }
  }
}