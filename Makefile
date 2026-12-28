PYTHON ?= python3
PYTHONPATH := src

.PHONY: test verify-raw demo disease family cancer degree temporal random smoke gate2 clean

test:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m unittest discover -s tests -v

verify-raw:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) scripts/verify_raw_inputs.py

demo:
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli demo --outdir data/demo

disease: demo
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli make-splits --associations data/demo/associations.csv --entities data/demo/entities.csv --strategy disease_heldout --k 4 --repeats 2 --outdir splits/demo/disease_heldout
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli audit --assignments splits/demo/disease_heldout/assignments.csv --entities data/demo/entities.csv --strategy disease_heldout --min-test-positives 10 --min-test-diseases 3 --out splits/demo/disease_heldout/audit.json

family: demo
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli make-splits --associations data/demo/associations.csv --entities data/demo/entities.csv --strategy family_heldout --k 4 --repeats 2 --outdir splits/demo/family_heldout
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli audit --assignments splits/demo/family_heldout/assignments.csv --entities data/demo/entities.csv --strategy family_heldout --min-test-positives 5 --min-test-diseases 2 --out splits/demo/family_heldout/audit.json

cancer: demo
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli make-splits --associations data/demo/associations.csv --entities data/demo/entities.csv --strategy cancer_heldout --k 3 --repeats 2 --outdir splits/demo/cancer_heldout
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli audit --assignments splits/demo/cancer_heldout/assignments.csv --entities data/demo/entities.csv --strategy cancer_heldout --min-test-positives 5 --min-test-diseases 2 --out splits/demo/cancer_heldout/audit.json

degree: demo
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli make-splits --associations data/demo/associations.csv --entities data/demo/entities.csv --strategy degree_matched --entity-type ncrna --k 4 --repeats 2 --outdir splits/demo/degree_matched
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli audit --assignments splits/demo/degree_matched/assignments.csv --entities data/demo/entities.csv --strategy degree_matched --entity-type ncrna --min-test-positives 5 --min-test-diseases 2 --out splits/demo/degree_matched/audit.json

temporal: demo
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli make-splits --associations data/demo/associations.csv --entities data/demo/entities.csv --strategy temporal --cutoffs 2016 --gap 2 --outdir splits/demo/temporal
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli audit --assignments splits/demo/temporal/assignments.csv --entities data/demo/entities.csv --strategy temporal --cutoff 2016 --gap 2 --min-test-positives 3 --min-test-diseases 2 --out splits/demo/temporal/audit.json

random: demo
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli make-splits --associations data/demo/associations.csv --entities data/demo/entities.csv --strategy random --repeats 2 --outdir splits/demo/random
	PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m ncrna_bench.cli audit --assignments splits/demo/random/assignments.csv --entities data/demo/entities.csv --strategy random --min-test-positives 3 --min-test-diseases 2 --out splits/demo/random/audit.json

smoke: disease family cancer degree temporal random
	@echo "Synthetic split/audit demo complete. Inspect splits/demo/*/audit.json."

# Backward-compatible alias; this is a smoke test, not a permission gate.
gate2: smoke

clean:
	rm -rf splits/demo
