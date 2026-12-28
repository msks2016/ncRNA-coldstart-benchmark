"""Ranking metrics and paired resampling, dependency-free.

These implementations are intended for unit tests and early Gate 2/3 checks.
The modeling pipeline can later use scikit-learn for speed, but must reproduce
these definitions exactly (especially tie handling).
"""

from __future__ import annotations

import random
from statistics import mean
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


def _check_labels(y: Sequence[int], scores: Sequence[float]) -> None:
    if len(y) != len(scores):
        raise ValueError("y and scores must have the same length")
    if not y:
        raise ValueError("empty input")
    if any(int(v) not in (0, 1) for v in y):
        raise ValueError("labels must be 0/1")


def roc_auc(y: Sequence[int], scores: Sequence[float]) -> Optional[float]:
    """Tie-aware ROC AUC via Mann-Whitney ranks.

    Returns None when only one class is present.
    """
    _check_labels(y, scores)
    n_pos = sum(1 for v in y if int(v) == 1)
    n_neg = len(y) - n_pos
    if n_pos == 0 or n_neg == 0:
        return None
    order = sorted(range(len(y)), key=lambda i: (scores[i], i))
    ranks = [0.0] * len(y)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and scores[order[j]] == scores[order[i]]:
            j += 1
        avg_rank = (i + 1 + j) / 2.0  # ranks are 1-based; average of i+1..j
        for k in range(i, j):
            ranks[order[k]] = avg_rank
        i = j
    rank_sum_pos = sum(ranks[i] for i, value in enumerate(y) if int(value) == 1)
    return (rank_sum_pos - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def average_precision(y: Sequence[int], scores: Sequence[float]) -> Optional[float]:
    _check_labels(y, scores)
    n_pos = sum(1 for v in y if int(v) == 1)
    if n_pos == 0:
        return None
    order = sorted(range(len(y)), key=lambda i: (-scores[i], -int(y[i]), i))
    tp = 0
    fp = 0
    total = 0.0
    for i in order:
        if int(y[i]) == 1:
            tp += 1
            total += tp / (tp + fp)
        else:
            fp += 1
    return total / n_pos


def hits_at_k(y: Sequence[int], scores: Sequence[float], k: int) -> Optional[float]:
    _check_labels(y, scores)
    if k < 1:
        raise ValueError("k must be >= 1")
    if not any(int(v) == 1 for v in y):
        return None
    order = sorted(range(len(y)), key=lambda i: (-scores[i], -int(y[i]), i))
    return 1.0 if any(int(y[i]) == 1 for i in order[:k]) else 0.0


def mrr(y: Sequence[int], scores: Sequence[float]) -> Optional[float]:
    _check_labels(y, scores)
    order = sorted(range(len(y)), key=lambda i: (-scores[i], -int(y[i]), i))
    for rank, i in enumerate(order, start=1):
        if int(y[i]) == 1:
            return 1.0 / rank
    return None


def macro_auroc(
    groups: Dict[str, Tuple[Sequence[int], Sequence[float]]]
) -> Tuple[Optional[float], Dict[str, Optional[float]]]:
    per_group = {name: roc_auc(y, s) for name, (y, s) in groups.items()}
    values = [value for value in per_group.values() if value is not None]
    return (mean(values) if values else None), per_group


def macro_average_precision(
    groups: Dict[str, Tuple[Sequence[int], Sequence[float]]]
) -> Tuple[Optional[float], Dict[str, Optional[float]]]:
    per_group = {name: average_precision(y, s) for name, (y, s) in groups.items()}
    values = [value for value in per_group.values() if value is not None]
    return (mean(values) if values else None), per_group


def bootstrap_ci(
    values: Sequence[float],
    n_boot: int = 2000,
    alpha: float = 0.05,
    seed: int = 20261107,
) -> Optional[Tuple[float, float]]:
    """Percentile bootstrap CI for a mean."""
    values = [float(v) for v in values if v is not None]
    if len(values) < 2:
        return None
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        sample = [values[rng.randrange(len(values))] for _ in range(len(values))]
        means.append(mean(sample))
    means.sort()
    lower = means[max(0, int((alpha / 2.0) * (len(means) - 1)))]
    upper = means[min(len(means) - 1, int((1.0 - alpha / 2.0) * (len(means) - 1)))]
    return lower, upper


def paired_bootstrap_diff(
    a: Sequence[float],
    b: Sequence[float],
    n_boot: int = 2000,
    alpha: float = 0.05,
    seed: int = 20261107,
) -> Optional[Dict[str, float]]:
    """Paired bootstrap of mean(a) - mean(b) over the same groups/seeds."""
    if len(a) != len(b) or len(a) < 2:
        return None
    diffs = [float(x) - float(y) for x, y in zip(a, b)]
    rng = random.Random(seed)
    boot = []
    for _ in range(n_boot):
        sample = [diffs[rng.randrange(len(diffs))] for _ in range(len(diffs))]
        boot.append(mean(sample))
    boot.sort()
    lower = boot[max(0, int((alpha / 2.0) * (len(boot) - 1)))]
    upper = boot[min(len(boot) - 1, int((1.0 - alpha / 2.0) * (len(boot) - 1)))]
    return {
        "mean_diff": mean(diffs),
        "ci_lower": lower,
        "ci_upper": upper,
        "p_two_sided_approx": 2.0 * min(
            sum(1 for value in boot if value <= 0) / len(boot),
            sum(1 for value in boot if value >= 0) / len(boot),
        ),
    }
