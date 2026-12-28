"""MeSH tree-number hierarchy utilities.

MeSH tree numbers are dotted hierarchical codes (e.g. C08.381.540). A descriptor
is an ancestor of another when one of its tree numbers is a dotted prefix of one
of the other's. This is the hierarchy used for the main MeSH-based analysis.
"""

from __future__ import annotations

import json
from typing import Dict, Iterable, List, Optional, Set


class MeshTreeIndex:
    def __init__(self, tree_by_id: Dict[str, Iterable[str]]):
        self.tree_by_id: Dict[str, Set[str]] = {
            str(key).upper(): {str(value) for value in values if value}
            for key, values in tree_by_id.items()
        }

    @classmethod
    def from_json(cls, path: str) -> "MeshTreeIndex":
        return cls(json.load(open(path, encoding="utf-8")))

    def trees(self, mesh_id: str) -> Set[str]:
        return set(self.tree_by_id.get(str(mesh_id).upper(), set()))

    def prefixes(self, tree: str) -> Set[str]:
        parts = str(tree).split(".")
        return {".".join(parts[:i]) for i in range(1, len(parts) + 1)}

    def ancestors(self, mesh_id: str) -> Set[str]:
        out: Set[str] = set()
        for tree in self.trees(mesh_id):
            out |= self.prefixes(tree)
        return out

    def is_ancestor(self, ancestor_id: str, descendant_id: str) -> bool:
        for a in self.trees(ancestor_id):
            for b in self.trees(descendant_id):
                if b == a or b.startswith(a + "."):
                    return True
        return False

    def related(self, a: str, b: str) -> bool:
        return str(a).upper() == str(b).upper() or self.is_ancestor(a, b) or self.is_ancestor(b, a)

    def is_cancer(self, mesh_id: str) -> bool:
        return any(tree == "C04" or tree.startswith("C04.") for tree in self.trees(mesh_id))
