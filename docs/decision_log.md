# Decision log

Format: date — decision — status — rationale.

---

## D001 — Primary miRNA source

**Default:** HMDD v4, not MNDR v3.  
**Status:** proposed; needs project-lead confirmation.  
**Rationale:** HMDD has cleaner disease vocabulary and PMID coverage; MNDR can be a sensitivity/union analysis. The brief uses both names.

## D002 — Negative sampling

**Default:** 1:1 degree-matched unobserved pairs for the main analysis; 1:5 as sensitivity.  
**Status:** proposed.  
**Rationale:** balances statistical power and realism; degree matching reduces popularity confounding. “Unobserved” is not “negative”; this must be stated in every results table.

## D003 — miRNA family definition

**Default:** seed family (positions 2–8) as primary; sequence cluster (CD-HIT-EST) as sensitivity.  
**Status:** proposed.  
**Rationale:** seed family is biologically interpretable and easy to reproduce; sequence clusters capture broader homology.

## D004 — lncRNA grouping

**Default:** sequence cluster (CD-HIT-EST at 80% identity) as primary; host-gene/locus as secondary.  
**Status:** proposed.  
**Rationale:** sequence clusters are less dependent on annotation version; host-gene grouping can merge unrelated loci.

## D005 — Cancer ontology exclusion

**Default:** hold out all DOID neoplasm-subtree diseases; train on non-cancer diseases; exclude any ancestor/descendant of test/validation cancers from training.  
**Status:** proposed.  
**Rationale:** prevents ontology leakage; the cost is a smaller training pool, which must be reported.

## D006 — Temporal cutoffs

**Default:** pre-register 2–3 cutoffs after inspecting year distributions; require ≥50 test positives per cutoff.  
**Status:** pending data.  
**Rationale:** cutoffs cannot be chosen after seeing model results.

## D007 — Text embeddings

**Default:** excluded from the main feature set; included only as a literature-aware ablation.  
**Status:** accepted in protocol.  
**Rationale:** pretrained biomedical LMs cannot be treated as leakage-free for temporal claims.

## D008 — Matrix completion

**Default:** warm-start MC reports “not applicable” for truly cold entities; an inductive SIMCCDA/SIMCLDA-style variant is a separate baseline.  
**Status:** accepted in protocol.  
**Rationale:** a model that cannot score a cold entity should not be given a fake score.

## D009 — Tuning budget

**Default:** 30 configurations per model per strategy; validation-only selection; same budget for all models.  
**Status:** proposed; depends on compute.  
**Rationale:** fairness and reproducibility.

## D010 — Seeds

**Default:** 10 partition seeds × 10 model seeds; reduce only with a pre-registered compute justification.  
**Status:** proposed; depends on compute.  
**Rationale:** stable paired tests and CIs.

## D011 — Primary metric

**Default:** per-disease macro AUROC.  
**Status:** accepted in protocol.  
**Rationale:** avoids dominance by high-degree diseases; complemented by AUPR, Hits@k, MRR.

## D012 — Journal target

**Default:** BMC Bioinformatics primary; Scientific Reports / PeerJ backup; Briefings in Bioinformatics stretch.  
**Status:** proposed.  
**Rationale:** benchmark/negative-result papers fit BMC Bioinformatics; BIB would require a stronger biological or methodological advance.

## D013 — Three-tier ontology analysis

**Decision:** MeSH tree is the main ontology; DOID-only is a sensitivity; LOCAL IDs are training-only.  
**Status:** adopted 2026-11-07.  
**Rationale:** the hybrid data layer cannot be treated as one hierarchy. A MeSH-only disease and a DOID disease can be ontologically related without a crosswalk, so main splits must use one hierarchy. DOID remains for cancer labelling and comparability.

## D014 — Leaf-only ontology closure

**Decision:** closure splits test leaf diseases only; broad ancestors are training-only.  
**Status:** adopted 2026-11-07.  
**Rationale:** testing broad ancestors plus full ancestor/descendant exclusion removed almost all training data and produced empty folds. Leaf-only closure keeps training usable and blocks the intended leakage.

## D015 — Entity-resolution minimum

**Decision:** case-fold miRNA to lower-case `hsa-...`, lncRNA and circRNA to upper-case; exact miRBase/HGNC/Ensembl/coordinate resolution is still required.  
**Status:** adopted as minimum fix.  
**Rationale:** 49 case-variant ncRNA duplicates and 16 duplicate pairs were found. Case folding is necessary but not sufficient.

## D016 — Evidence filter

**Decision:** main analysis excludes HMDD `other`, keeps LncRNADisease causal records, and uses all CircR2Disease records; full evidence set is sensitivity.  
**Status:** adopted 2026-11-07.  
**Rationale:** `other` is unclassified; non-causal Lnc records are weaker evidence. Report both.

## D017 — Compute

**Decision:** CPU is sufficient for the ~10k-node / ~45k-edge GNN phase; GPU optional.  
**Status:** adopted.  
**Rationale:** graph size is small.

## D018 — Canary evaluation protocol

**Decision:** the canary uses **global ranking over eligible candidates**, not sampled test negatives. Pairs absent from all known-positive sources remain **unlabeled**; if sampled, they are used **only for training**. Known positives are ranked against eligible candidates; Hits@k and MRR are the primary canary metrics. AUROC/AUPR are reported only when a justified negative set is defined.  
**Status:** adopted 2026-11-08.  
**Rationale:** sampled unlabeled pairs are not verified negatives; using them as test negatives would make AUROC a measure of the sampler, not the model.

## D019 — Split v1 deferred

**Decision:** do not freeze split v1 until the approved 965-case evidence review and the 55 cancer/neoplasm adjudications are consolidated. Current artifacts remain **v0.1-exploratory**.  
**Status:** superseded 2026-11-08 by D020.  
**Rationale:** v1 hashes must correspond to the reviewed evidence and frozen cancer definition, not the current exploratory tables.

## D020 — v1.0-provisional, not validated

**Decision:** label the hash-pinned release **v1.0-provisional (AI-assisted)**. Record two deviations before any model run: DOID distinct-string coverage is **58.7%**, below the original 85% gate; human double-curation is **0%**. Retain the three-tier coverage design as a pre-specified deviation.  
**Status:** adopted 2026-11-08.  
**Rationale:** “frozen” must mean hashes are pinned, not that the benchmark is validated. Any human mapping changes trigger v1.1 and a statement that changes were not result-driven.

## D022 — Human double-curation cutoff

**Decision:** if the 757 mapped strings are not double-curated by **2026-11-23 00:00 Asia/Shanghai**, proceed with v1.0-provisional and state the limitation. Do not claim human precision before that review is complete.  
**Status:** adopted 2026-11-09.  
**Rationale:** the original two-week gate (2026-11-07 → 2026-11-21) has not been met; the cutoff is the working date after which analysis proceeds without blocking indefinitely.

## D021 — Tier bypass and validation check

**Decision:** MeSH splits use MESH-only tables; DOID splits use DOID-only tables. LOCAL/DOID-only pairs do not enter MeSH training. Cold-split validation/test group overlap is zero.  
**Status:** verified 2026-11-08; `splits/v1.0/TIER_BYPASS_CHECK.json`.  
**Rationale:** a hybrid graph would bypass MeSH closure; the default MeSH experiments must not use it.
