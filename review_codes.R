codes <- c(nd = "no active DOID concept for this string",
           mh = "MeSH heading, not represented in DOID",
           np = "not a disease concept (process, phenotype or finding)",
           mu = "several DOIDs plausible; string does not decide")

other <- function(decision, note, conf = NA) {
  if (note %in% names(codes)) note <- unname(codes[note])
  save_decision(cur$sheet, cur$row, decision, conf = conf, note = note)
}