"""DOID OBO parsing and disease-name candidate generation.

The mapper is deliberately conservative: a single exact or unique MeSH-xref
match can be auto-accepted, but fuzzy matches are flagged for review unless
they are very close. The goal is a reproducible candidate table, not silent
ontology collapse.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import difflib
import re
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

try:
    from rapidfuzz import fuzz as _rf_fuzz
    from rapidfuzz import process as _rf_process
except ImportError:  # pragma: no cover - optional speedup
    _rf_fuzz = None
    _rf_process = None


def load_mondo_mesh_crosswalk(path: str) -> Dict[str, Set[str]]:
    """Extract MeSH -> DOID links from MONDO OBO xrefs."""
    mapping: Dict[str, Set[str]] = {}
    doids: Set[str] = set()
    meshes: Set[str] = set()
    in_term = False

    def flush() -> None:
        nonlocal doids, meshes
        if doids and meshes:
            for mesh in meshes:
                mapping.setdefault(mesh, set()).update(doids)
        doids, meshes = set(), set()

    for raw in open(path, encoding="utf-8", errors="ignore"):
        line = raw.rstrip("\n")
        if line == "[Term]":
            flush()
            in_term = True
        elif line.startswith("[") and line != "[Term]":
            flush()
            in_term = False
        elif in_term and line.startswith("xref: "):
            xref = line[6:].strip()
            upper = xref.upper()
            if upper.startswith("DOID:"):
                doids.add(xref.split(":", 1)[1].strip())
            elif upper.startswith("MESH:"):
                meshes.add(xref.split(":", 1)[1].strip().upper())
    flush()
    return mapping


def normalize_name(value: str) -> str:
    text = str(value or "").strip().lower()
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def _token_set(value: str) -> Set[str]:
    return set(normalize_name(value).split())


def query_variants(value: str) -> List[str]:
    """Generate deterministic spelling/format variants used in MeSH labels.

    MeSH uses inverted labels ("Carcinoma, Hepatocellular") and the plural
    "Neoplasms" where DOID usually uses "cancer". These variants are only
    candidate generators; they are not accepted without a match.
    """
    base = normalize_name(value)
    variants: Set[str] = {base}
    raw = str(value or "").strip()
    if "," in raw:
        parts = [part.strip() for part in raw.split(",") if part.strip()]
        if len(parts) == 2:
            variants.add(normalize_name(parts[1] + " " + parts[0]))
    for text in list(variants):
        variants.add(text.replace("neoplasms", "cancer"))
        variants.add(text.replace("neoplasms", "neoplasm"))
        variants.add(text.replace("neoplasm", "cancer"))
        variants.add(text.replace("tumors", "cancer"))
        variants.add(text.replace("tumour", "tumor"))
    return [v for v in variants if v]


def _similarity(a: str, b: str) -> float:
    na, nb = normalize_name(a), normalize_name(b)
    if not na or not nb:
        return 0.0
    if _rf_fuzz is not None:
        seq = _rf_fuzz.ratio(na, nb) / 100.0
    else:
        seq = difflib.SequenceMatcher(None, na, nb).ratio()
    ta, tb = _token_set(na), _token_set(nb)
    jac = len(ta & tb) / len(ta | tb) if (ta | tb) else 0.0
    return 0.65 * seq + 0.35 * jac


@dataclass
class DoidTerm:
    id: str
    name: str = ""
    synonyms: List[Tuple[str, str]] = field(default_factory=list)
    xrefs: List[str] = field(default_factory=list)
    parents: List[str] = field(default_factory=list)
    alt_ids: List[str] = field(default_factory=list)
    obsolete: bool = False


class DoidIndex:
    def __init__(self, terms: Dict[str, DoidTerm]):
        self.terms = {tid: term for tid, term in terms.items() if not term.obsolete}
        self.aliases: Dict[str, Set[str]] = {}
        self._alias_tokens: Dict[str, Set[str]] = {}
        self.mesh_xrefs: Dict[str, Set[str]] = {}
        self.mondo_mesh_xrefs: Dict[str, Set[str]] = {}
        for tid, term in self.terms.items():
            for label in [term.name] + [syn for syn, _ in term.synonyms]:
                key = normalize_name(label)
                if key:
                    self.aliases.setdefault(key, set()).add(tid)
                    for token in set(key.split()):
                        self._alias_tokens.setdefault(token, set()).add(key)
            for xref in term.xrefs:
                if xref.upper().startswith("MESH:"):
                    mesh = xref.split(":", 1)[1].strip().upper()
                    self.mesh_xrefs.setdefault(mesh, set()).add(tid)
        self._ancestors: Dict[str, Set[str]] = {}

    @classmethod
    def from_obo(cls, path: str) -> "DoidIndex":
        terms: Dict[str, DoidTerm] = {}
        current: Optional[DoidTerm] = None
        for raw in open(path, encoding="utf-8", errors="ignore"):
            line = raw.rstrip("\n")
            if line == "[Term]":
                if current and current.id:
                    terms[current.id] = current
                current = DoidTerm(id="")
                continue
            if line.startswith("[") and line.endswith("]"):
                # Typedef/Instance blocks are not disease terms. Close the
                # current term and ignore the block so its id cannot overwrite
                # a real DOID.
                if current and current.id:
                    terms[current.id] = current
                current = None
                continue
            if current is None:
                continue
            if line.startswith("id: "):
                current.id = line[4:].strip()
            elif line.startswith("name: "):
                current.name = line[6:].strip()
            elif line.startswith("synonym: "):
                match = re.match(r'synonym: "(.*?)" (EXACT|NARROW|BROAD|RELATED)', line)
                if match:
                    current.synonyms.append((match.group(1), match.group(2)))
            elif line.startswith("xref: "):
                current.xrefs.append(line[6:].strip())
            elif line.startswith("is_a: "):
                current.parents.append(line[6:].split("!")[0].strip())
            elif line.startswith("alt_id: "):
                current.alt_ids.append(line[8:].strip())
            elif line.startswith("is_obsolete: true"):
                current.obsolete = True
        if current and current.id:
            terms[current.id] = current
        return cls(terms)

    def name(self, doid: str) -> str:
        term = self.terms.get(doid)
        return term.name if term else ""

    def exact(self, label: str) -> Set[str]:
        found: Set[str] = set()
        for variant in query_variants(label):
            found |= self.aliases.get(variant, set())
        return found

    def add_mondo_crosswalk(self, mapping: Dict[str, Iterable[str]]) -> None:
        """Add MeSH-to-DOID links curated in MONDO.

        MONDO is used only as a crosswalk; the analysis still uses DOID IDs.
        """
        for mesh, doids in mapping.items():
            known = {d for d in doids if d in self.terms}
            if known:
                self.mondo_mesh_xrefs.setdefault(str(mesh).upper(), set()).update(known)

    def mesh(self, mesh_id: str) -> Set[str]:
        key = str(mesh_id).upper()
        # Prefer MONDO's curated crosswalk when it is available.
        if self.mondo_mesh_xrefs.get(key):
            return set(self.mondo_mesh_xrefs[key])
        return set(self.mesh_xrefs.get(key, set()))

    def ancestors(self, doid: str) -> Set[str]:
        if doid in self._ancestors:
            return self._ancestors[doid]
        seen: Set[str] = set()
        stack = list(self.terms.get(doid, DoidTerm(id=doid)).parents)
        while stack:
            parent = stack.pop()
            if parent in seen:
                continue
            seen.add(parent)
            stack.extend(self.terms.get(parent, DoidTerm(id=parent)).parents)
        self._ancestors[doid] = seen
        return seen

    def is_related(self, a: str, b: str) -> bool:
        return a == b or a in self.ancestors(b) or b in self.ancestors(a)

    def score(self, query: str, doid: str) -> float:
        term = self.terms.get(doid)
        if not term:
            return 0.0
        labels = [term.name] + [syn for syn, _ in term.synonyms]
        return max(
            (_similarity(variant, label) for variant in query_variants(query) for label in labels if label),
            default=0.0,
        )

    def fuzzy(self, query: str, top_n: int = 5) -> List[Tuple[float, str, str]]:
        """Return (score, doid, matching label) candidates, deduplicated by DOID."""
        best: Dict[str, Tuple[float, str]] = {}
        variants = query_variants(query)
        candidate_keys: Set[str] = set()
        for variant in variants:
            tokens = set(variant.split())
            # Rare tokens are more informative; cap the candidate set.
            ranked = sorted(tokens, key=lambda token: len(self._alias_tokens.get(token, ())))
            for token in ranked[:4]:
                candidate_keys |= self._alias_tokens.get(token, set())
        if not candidate_keys:
            candidate_keys = set(self.aliases)
        keys_to_score = candidate_keys
        for key in keys_to_score:
            score = max((_similarity(variant, key) for variant in variants), default=0.0)
            if score < 0.45:
                continue
            for doid in self.aliases[key]:
                if doid not in best or score > best[doid][0]:
                    best[doid] = (score, key)
        ranked = sorted(((score, doid, label) for doid, (score, label) in best.items()), reverse=True)
        return ranked[:top_n]

    def candidate_row(self, query: str, mesh_id: Optional[str] = None, mesh_label: Optional[str] = None) -> Dict[str, object]:
        exact = sorted(self.exact(query))
        mesh_ids = sorted(self.mesh(mesh_id)) if mesh_id else []
        need_fuzzy = not exact and not (len(mesh_ids) == 1)
        fuzzy = self.fuzzy(query, top_n=5) if need_fuzzy else []
        fuzzy_best = fuzzy[0] if fuzzy else (0.0, "", "")
        fuzzy_margin = (fuzzy[0][0] - fuzzy[1][0]) if len(fuzzy) > 1 else (1.0 if fuzzy else 0.0)

        final_doid = ""
        final_name = ""
        method = "unmapped"
        confidence = 0.0
        review = "review"
        notes: List[str] = []

        if len(exact) == 1:
            final_doid = exact[0]
            method = "exact"
            confidence = 1.0
            review = "auto"
        elif len(exact) > 1:
            method = "ambiguous_exact"
            notes.append(f"{len(exact)} exact DOID aliases")
        elif mesh_ids:
            mesh_ranked = sorted(((self.score(query, d), d) for d in mesh_ids), reverse=True)
            mesh_best_score, mesh_best = mesh_ranked[0]
            if len(mesh_ids) == 1:
                final_doid = mesh_best
                method = "mesh_unique"
                confidence = 0.95
                review = "auto"
            elif mesh_best_score - (mesh_ranked[1][0] if len(mesh_ranked) > 1 else 0) >= 0.10:
                final_doid = mesh_best
                method = "mesh_best"
                confidence = 0.8
                review = "review"
                notes.append("multiple DOIDs share this MeSH xref; chose closest name")
            else:
                method = "ambiguous_mesh"
                notes.append(f"{len(mesh_ids)} DOIDs share this MeSH xref")
        elif fuzzy and fuzzy_best[0] >= 0.86 and fuzzy_margin >= 0.03:
            final_doid = fuzzy_best[1]
            method = "fuzzy_high"
            confidence = 0.75
            review = "review"
        elif fuzzy and fuzzy_best[0] >= 0.70:
            final_doid = fuzzy_best[1]
            method = "fuzzy_low"
            confidence = 0.4
            review = "review"
            notes.append("low-confidence fuzzy match; do not use without review")

        if final_doid:
            final_name = self.name(final_doid)
        suggested_doid = final_doid
        suggested_name = final_name
        # Only auto-accepted matches are used for the main table. Review rows
        # keep a suggestion, but final_doid stays empty until a human accepts it.
        if review != "auto":
            final_doid = ""
            final_name = ""

        return {
            "raw_disease_name": query,
            "normalized_name": normalize_name(query),
            "mesh_id": mesh_id or "",
            "mesh_label": mesh_label or "",
            "exact_doid": ";".join(exact),
            "exact_names": ";".join(self.name(d) for d in exact),
            "mesh_doids": ";".join(mesh_ids),
            "mesh_names": ";".join(self.name(d) for d in mesh_ids),
            "fuzzy_doid": fuzzy_best[1],
            "fuzzy_name": fuzzy_best[2],
            "fuzzy_score": round(float(fuzzy_best[0]), 4),
            "fuzzy_margin": round(float(fuzzy_margin), 4),
            "suggested_doid": suggested_doid,
            "suggested_name": suggested_name,
            "final_doid": final_doid,
            "final_name": final_name,
            "match_method": method,
            "confidence": confidence,
            "review_status": review,
            "notes": "; ".join(notes),
        }
