# Human review return folder

Copy the completed blinded sheets here, keeping the same names:

- precision_99.csv
- mapped_757.csv
- unmapped_208.csv
- tail_919.csv
- auto_839.csv
- cancer_55.csv
- blockers_16.csv

For two reviewers, use reviewer_A/ and reviewer_B/ subfolders with the same names.

Validate with:

    .venv/bin/python scripts/check_review_completion.py --dir data/curation/human_review_return

See docs/human_review_protocol.md.
