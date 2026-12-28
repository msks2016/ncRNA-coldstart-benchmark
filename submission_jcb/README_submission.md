# Journal of Computational Biology submission package

**Article:** Cold-start generalization in ncRNA–disease association prediction: a leakage-free evaluation protocol, a popularity baseline and a fixed-budget graph stress test

**Target:** Journal of Computational Biology (Mary Ann Liebert)  
**Article type:** Research Article / benchmark study; the cover letter asks the editor to consider the Reviews/benchmark category.

## Files

- `JCB_Manuscript.docx` — main manuscript with authors, affiliations, 62 references, 7 tables and 6 figures.
- `JCB_Title_Page.docx` — separate title page.
- `JCB_Cover_Letter.docx` — cover letter.
- `JCB_Highlights.docx` — five highlights.
- `JCB_Graphical_Abstract.tiff` — graphical abstract, 600 dpi, RGB.
- `Figures/Fig1.tiff` … `Fig6.tiff` — separate 600 dpi figures.
- `Tables/Table_1.xlsx` … `Table_7.xlsx` — editable main tables.
- `Tables/Table_S5_full_11_splits.xlsx` — full 11-split supplement.
- `JCB_Supplementary_Information.docx` — Online Resources 1–5.
- `Supplementary/Online_Resource_1.xlsx` … `Online_Resource_4.xlsx` — machine-readable tables.
- `COLD_AUDIT_protocol.md` — protocol and leakage taxonomy.

## Final analysis grid

- 11 audited split families; 69,362 raw records, 44,273 unique pairs, 2,723 reviewed disease strings.
- GCN: three-seed mean ± SD on every split, including the DOID layer and the additional temporal splits.
- GraphSAGE/MLP: 5 folds × 3 seeds for disease_heldout and family_miRNA; 3 seeds for the other four splits.
- Content: type-specific logistic models (miRNA, lncRNA, circRNA) averaged over repeats 0–2 and folds 1–4 where available.
- Label propagation and per-type network consistency projection (NCP) are the published similarity baselines.
- Matrix completion coverage and unsupported pairs are reported explicitly.

## Before submission

1. Confirm the journal's current subscription/hybrid route and any page charges.
2. Check the reference style against the current JCB author guidelines.
3. Submit as a Research Article and ask the editor to consider the Reviews/benchmark category.
4. Upload the main manuscript, title page, figures, tables and supplementary files separately.
