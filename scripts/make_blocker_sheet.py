#!/usr/bin/env python3
"""Create the 17-row decision sheet for v1 blockers."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

rows = [
    ["M01", "mapping", "Laryngeal Neoplasms", 113, "DOID:2596;DOID:2598", "larynx cancer;laryngeal benign neoplasm", "Broad neoplasm; DOID has malignant and benign siblings, no generic node.", "unmapped", "", "", "", "Do not choose a malignant or benign sibling from a broad label; keep MeSH concept in the main tier.", "", "", "", "", "", "", ""],
    ["M02", "mapping", "Insulin Resistance", 58, "DOID:9352", "type 2 diabetes mellitus", "DOID uses the term as a T2D synonym; concepts differ.", "unmapped", "", "", "", "A T2D node would mislabel insulin resistance; lose DOID only.", "", "", "", "", "", "", ""],
    ["M03", "mapping", "Skin Neoplasms", 35, "DOID:3165;DOID:4159", "skin benign neoplasm;skin cancer", "Broad neoplasm; benign and malignant siblings.", "unmapped", "", "", "", "No generic skin-neoplasm node; do not guess.", "", "", "", "", "", "", ""],
    ["M04", "mapping", "Testicular Germ Cell Tumor", 34, "DOID:5557;DOID:4087;DOID:4743", "testicular germ cell cancer;testicular pure germ cell tumor;mixed testicular germ cell tumor", "Pure, mixed, and malignant nodes; no generic tumor node.", "unmapped", "", "", "", "Source is broad and includes non-malignant teratoma; do not collapse to cancer.", "", "", "", "", "", "", ""],
    ["M05", "mapping", "Neoplasms", 29, "DOID:14566;DOID:162", "disease of cellular proliferation;cancer", "Broad neoplasm vs cancer.", "mapped", "DOID:14566", "broader", "", "Use the neoplasm node, not cancer.", "", "", "", "", "", "", ""],
    ["M06", "mapping", "Hypertension, Pregnancy-Induced", 20, "DOID:10591", "pre-eclampsia", "Only pre-eclampsia exists; gestational hypertension is distinct.", "unmapped", "", "", "", "Do not collapse gestational hypertension into pre-eclampsia.", "", "", "", "", "", "", ""],
    ["M07", "mapping", "Zika Virus Infection", 19, "DOID:0060478;DOID:0080180", "Zika fever;Zika virus congenital syndrome", "General infection vs congenital syndrome.", "mapped", "DOID:0060478", "narrower", "", "Zika fever is the general infectious disease node; congenital syndrome is a separate entity.", "", "", "", "", "", "", ""],
    ["M08", "mapping", "Ependymoma", 14, "DOID:4844;DOID:5075;DOID:5505", "benign ependymoma;myxopapillary ependymoma;papillary ependymoma", "No generic ependymoma node.", "unmapped", "", "", "", "Subtype mapping would over-specify.", "", "", "", "", "", "", ""],
    ["M09", "mapping", "Astrocytoma", 10, "DOID:3069;DOID:3078;DOID:4851;DOID:5077;DOID:6726;DOID:6811;DOID:7005;DOID:7007;DOID:7008", "malignant astrocytoma;anaplastic astrocytoma;pilocytic astrocytoma;subependymal giant cell astrocytoma;fibrillary astrocytoma;juvenile pilocytic astrocytoma;gemistocytic astrocytoma;childhood cerebral astrocytoma;protoplasmic astrocytoma", "No generic astrocytoma node.", "unmapped", "", "", "", "Subtype mapping would over-specify.", "", "", "", "", "", "", ""],
    ["M10", "mapping", "Cushing Syndrome", 10, "DOID:3946;DOID:0060890", "pituitary-dependent Cushing's disease;ectopic Cushing syndrome", "No generic Cushing node; DOID:446 has a wrong synonym.", "unmapped", "", "", "", "Do not use the wrong synonym; no generic node.", "", "", "", "", "", "", ""],
    ["M11", "mapping+cancer", "Urologic Neoplasms", 9, "DOID:731;DOID:3996", "urinary system benign neoplasm;urinary system cancer", "Broad neoplasm; benign and malignant siblings.", "unmapped", "", "", "not_applicable", "No generic urologic-neoplasm node; keep MeSH, exclude from DOID cancer split.", "", "", "", "", "", "", ""],
    ["M12", "mapping", "Neurosyphilis", 8, "DOID:10035;DOID:10039;DOID:9988", "asymptomatic neurosyphilis;late congenital syphilis;tertiary neurosyphilis", "No generic neurosyphilis node.", "unmapped", "", "", "", "Subtype mapping would over-specify.", "", "", "", "", "", "", ""],
    ["M13", "mapping", "Heart Failure, Acute", 6, "DOID:6000;DOID:9651;DOID:9775", "congestive heart failure;systolic heart failure;diastolic heart failure", "No acute generic node.", "unmapped", "", "", "", "Do not choose a chronic subtype for an acute label.", "", "", "", "", "", "", ""],
    ["M14", "mapping", "Osteochondromatosis", 1, "DOID:4624", "Ollier disease", "DOID synonym is used for Ollier disease and hereditary multiple exostoses; ambiguous.", "unmapped", "", "", "", "Do not choose one syndrome from an ambiguous synonym.", "", "", "", "", "", "", ""],
    ["M15", "mapping", "Uterine Cervical Dysplasia", 1, "DOID:8991", "cervix uteri carcinoma in situ", "DOID has carcinoma in situ, not generic dysplasia/CIN I-II.", "unmapped", "", "", "", "Do not map dysplasia to carcinoma in situ.", "", "", "", "", "", "", ""],
    ["C01", "cancer", "Lymphomatoid Granulomatosis", 1, "DOID:0081307", "lymphomatoid granulomatosis", "Grade 3 behaves as lymphoma, but DOID does not classify it as cancer.", "keep_mapping", "DOID:0081307", "", "not_cancer", "Strict DOID definition: not cancer. Record the grade-3 clinical caveat.", "", "", "", "", "", "", ""],
]

header = ["blocker_id","blocker_type","raw_disease_name","n_records_total","candidate_doids","candidate_names","issue","recommended_decision","recommended_doid","recommended_relation","recommended_cancer_label","rationale","final_decision","final_doid","relation","final_cancer_label","reviewer_id","reviewed_at","notes"]
out = ROOT / "data/curation/v1_blockers_decision_sheet.csv"
with out.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(header)
    writer.writerows(rows)
print("wrote", out, "rows", len(rows))
