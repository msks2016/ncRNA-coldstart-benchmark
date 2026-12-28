"""Compute inter-curator decision Cohen's kappa and exact DOID agreement.

Expected CSV columns in each file:
    raw_disease_name, review_decision, review_doid

Allowed decisions: mapped, ambiguous, unmapped (case-insensitive).
Only strings with nonblank decisions from both curators enter decision kappa.
Exact DOID agreement is conditional on both curators selecting `mapped` and
providing a DOID. This is agreement, not mapping precision or accuracy.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

VALID_DECISIONS = {"mapped", "ambiguous", "unmapped"}


def load_sheet(path: Path) -> dict[str, dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"raw_disease_name", "review_decision", "review_doid"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: missing required column(s): {', '.join(sorted(missing))}")
        result: dict[str, dict[str, str]] = {}
        for line, row in enumerate(reader, start=2):
            key = (row.get("raw_disease_name") or "").strip()
            if not key:
                continue
            if key in result:
                raise ValueError(f"{path}:{line}: duplicate raw_disease_name {key!r}")
            decision = (row.get("review_decision") or "").strip().lower()
            doid = (row.get("review_doid") or "").strip()
            if decision and decision not in VALID_DECISIONS:
                raise ValueError(
                    f"{path}:{line}: invalid decision {decision!r} for {key!r}; "
                    f"use one of {', '.join(sorted(VALID_DECISIONS))}"
                )
            result[key] = {"decision": decision, "doid": doid}
    return result


def cohen_kappa(a: list[str], b: list[str]) -> tuple[float | None, float, float]:
    """Return (kappa, observed agreement, expected agreement)."""
    n = len(a)
    if n == 0:
        return None, float("nan"), float("nan")
    observed = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    expected = sum((ca[label] / n) * (cb[label] / n) for label in set(ca) | set(cb))
    if expected == 1:
        return (1.0 if observed == 1 else None), observed, expected
    return (observed - expected) / (1 - expected), observed, expected


def fmt(value: float | None) -> str:
    return "not estimable" if value is None else f"{value:.4f}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--curator1", type=Path, required=True)
    parser.add_argument("--curator2", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("data/curation/mapping_kappa.json"))
    args = parser.parse_args()

    try:
        c1, c2 = load_sheet(args.curator1), load_sheet(args.curator2)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    shared = sorted(set(c1) & set(c2))
    paired = [key for key in shared if c1[key]["decision"] and c2[key]["decision"]]
    result = {
        "curator1_rows": len(c1),
        "curator2_rows": len(c2),
        "shared": len(shared),
        "complete_pairs": len(paired),
        "decision_kappa": None,
        "decision_observed_agreement": None,
        "decision_expected_agreement": None,
        "both_mapped": 0,
        "both_mapped_with_doid": 0,
        "exact_doid_agreement": None,
    }
    print(f"Curator 1 rows with keys: {len(c1)}")
    print(f"Curator 2 rows with keys: {len(c2)}")
    print(f"Shared raw-disease names: {len(shared)}")
    print(f"Complete paired decisions: {len(paired)}")

    if paired:
        d1 = [c1[key]["decision"] for key in paired]
        d2 = [c2[key]["decision"] for key in paired]
        kappa, observed, expected = cohen_kappa(d1, d2)
        result.update({
            "decision_kappa": kappa,
            "decision_observed_agreement": observed,
            "decision_expected_agreement": expected,
        })
        print(f"Decision Cohen's kappa: {fmt(kappa)}")
        print(f"Decision observed agreement: {observed:.4f} ({sum(x == y for x, y in zip(d1, d2))}/{len(paired)})")
        print(f"Decision expected agreement: {expected:.4f}")
        print("Decision counts (curator 1): " + str(dict(Counter(d1))))
        print("Decision counts (curator 2): " + str(dict(Counter(d2))))

        jointly_mapped = [
            key for key in paired
            if c1[key]["decision"] == "mapped" and c2[key]["decision"] == "mapped"
        ]
        with_two_doids = [key for key in jointly_mapped if c1[key]["doid"] and c2[key]["doid"]]
        exact = sum(c1[key]["doid"] == c2[key]["doid"] for key in with_two_doids)
        result["both_mapped"] = len(jointly_mapped)
        result["both_mapped_with_doid"] = len(with_two_doids)
        result["exact_doid_agreement"] = (exact / len(with_two_doids)) if with_two_doids else None
        print(f"Both decisions mapped: {len(jointly_mapped)}")
        print(f"Both mapped with DOID recorded: {len(with_two_doids)}")
        print(f"Exact DOID agreement: {fmt(result['exact_doid_agreement'])}")
    else:
        print("Decision Cohen's kappa: not estimable (no complete paired decisions)")
        print("Exact DOID agreement: not estimable (no jointly mapped records)")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Note: agreement statistics do not establish mapping precision/accuracy; that requires an adjudicated reference standard.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
