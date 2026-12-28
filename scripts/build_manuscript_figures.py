#!/usr/bin/env python3
"""Build manuscript figures from frozen v1.1 artifacts."""

from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mplconfig"))
(ROOT / ".mplconfig").mkdir(exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = ROOT / "manuscript/figures"
DATA = OUT / "data"
OUT.mkdir(parents=True, exist_ok=True)
DATA.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.labelsize": 9,
    "legend.fontsize": 8,
    "figure.dpi": 300,
    "savefig.dpi": 600,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

BLUE = "#3B6EA8"
ORANGE = "#D07A3A"
GREEN = "#4C8C5A"
GREY = "#8A8A8A"
RED = "#B94A48"


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def fig1():
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.2); ax.axis("off")
    boxes = [
        (0.20, 3.5, 2.1, 1.1, "Raw sources\n69,362 records"),
        (2.50, 3.5, 2.1, 1.1, "Deduplicated\n44,273 pairs"),
        (4.80, 3.5, 2.1, 1.1, "Harmonized\n2,723 strings"),
        (7.10, 3.5, 2.5, 1.1, "Tiered evaluation\nMeSH primary\nDOID sensitivity"),
        (4.80, 1.2, 2.3, 1.1, "11 split families\n10 repeats"),
        (7.40, 1.2, 2.4, 1.1, "Leakage audit\nTier-bypass check"),
    ]
    for x, y, w, h, text in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.08",
                                    facecolor="#F3F6FA", edgecolor=BLUE, linewidth=1.0))
        ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=7.2 if w > 2.2 else 7.8)
    arrows = [((2.30,4.05),(2.50,4.05)), ((4.60,4.05),(4.80,4.05)),
              ((6.90,4.05),(7.10,4.05)), ((5.90,3.5),(5.90,2.3)),
              ((7.10,1.75),(7.40,1.75))]
    for a,b in arrows:
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=9,color=GREY,linewidth=1.0))
    ax.text(5.0, 0.55, "All splits are constructed after disease harmonization; no test or validation group enters training.",
            ha="center", va="center", fontsize=7.6, color="#333333")
    ax.set_title("", loc="left")
    save(fig, "Figure1_split_design")


def fig2():
    summary = json.load(open(ROOT / "data/processed/mapping_v1.1_summary.json"))
    counts = summary["decision_counts"]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1.25, 1]})
    ax = axes[0]
    labels = ["Mapped", "Ambiguous", "Unmapped"]
    vals = [counts["mapped"], counts["ambiguous"], counts["unmapped"]]
    colors = [BLUE, ORANGE, GREY]
    bars = ax.bar(labels, vals, color=colors, width=0.62)
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+18, f"{v:,}", ha="center", va="bottom", fontsize=8)
    ax.set_ylabel("Disease strings")
    ax.set_title("A  Mapping decisions (n = 2,723)", loc="left")
    ax.set_ylim(0, max(vals)*1.18)

    ax = axes[1]
    labels = ["Distinct\nstrings", "Records"]
    vals = [summary["doid_distinct_coverage"]*100, summary["doid_record_coverage"]*100]
    bars = ax.bar(labels, vals, color=[BLUE, GREEN], width=0.55)
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+1.8, f"{v:.1f}%", ha="center", va="bottom", fontsize=8)
    ax.axhline(85, color=RED, linestyle="--", linewidth=1.0)
    ax.text(0.30, 87, "85% gate", color=RED, ha="left", va="bottom", fontsize=7.5)
    ax.set_ylim(0, 100)
    ax.set_ylabel("DOID coverage (%)")
    ax.set_title("B  DOID coverage", loc="left")
    fig.suptitle("", x=0.01, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, "Figure2_mapping_coverage")
    pd.DataFrame({"decision": labels[:3], "count": vals[:3]}).to_csv(DATA / "figure2_mapping.csv", index=False)


def fig3():
    d = json.load(open(ROOT / "data/processed/v1.1/canary/global_ranking_popularity.json"))
    controls = ["warm_full", "warm_size_matched", "warm_size_class_matched", "disease_cold"]
    labels = ["Warm full", "Size-matched", "Size+class", "Disease-cold"]
    mrr = [d[c]["observed"]["macro_mrr"] for c in controls]
    h10 = [d[c]["observed"]["macro_hits10"] for c in controls]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=False)
    ax = axes[0]
    bars = ax.bar(labels, mrr, color=[BLUE, GREEN, ORANGE, RED], width=0.62)
    for b, v in zip(bars, mrr):
        ax.text(b.get_x()+b.get_width()/2, v+0.002, f"{v:.3f}", ha="center", va="bottom", fontsize=7.6)
    ax.axhline(0.0056, color=GREY, linestyle=":", linewidth=1.0)
    ax.set_ylabel("Macro MRR")
    ax.set_title("A  Popularity canary", loc="left")
    ax.set_ylim(0, max(mrr)*1.22)
    ax.tick_params(axis="x", rotation=20)

    ax = axes[1]
    bars = ax.bar(labels, h10, color=[BLUE, GREEN, ORANGE, RED], width=0.62)
    for b, v in zip(bars, h10):
        ax.text(b.get_x()+b.get_width()/2, v+0.005, f"{v:.3f}", ha="center", va="bottom", fontsize=7.6)
    ax.set_ylabel("Hits@10")
    ax.set_title("B  Top-10 recall", loc="left")
    ax.set_ylim(0, max(h10)*1.25)
    ax.tick_params(axis="x", rotation=20)
    fig.suptitle("", x=0.01, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, "Figure3_popularity_canary")
    pd.DataFrame({"control": controls, "macro_mrr": mrr, "hits10": h10}).to_csv(DATA / "figure3_canary.csv", index=False)


def fig4():
    rows = [
        ("miRNA", "content_pilot_miRNA_c01.json"),
        ("lncRNA", "content_pilot_lncRNA_c01.json"),
        ("circRNA", "content_pilot_circRNA_c01.json"),
    ]
    labels, content, pop = [], [], []
    for label, f in rows:
        d = json.load(open(ROOT / "data/processed/v1.1" / f))
        labels.append(label); content.append(d["content"]["macro_mrr"]); pop.append(d["popularity"]["macro_mrr"])
    x = np.arange(len(labels)); w = 0.34
    fig, ax = plt.subplots(figsize=(5.6, 2.9))
    b1 = ax.bar(x-w/2, content, w, label="Content", color=BLUE)
    b2 = ax.bar(x+w/2, pop, w, label="Type-matched popularity", color=ORANGE)
    for b in list(b1)+list(b2):
        ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.0015, f"{b.get_height():.4f}",
                ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.set_ylabel("Macro MRR")
    ax.set_ylim(0, max(content+pop)*1.26)
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.02))
    ax.set_title("", loc="left")
    fig.tight_layout()
    save(fig, "Figure4_content_baseline")
    pd.DataFrame({"type": labels, "content_mrr": content, "popularity_mrr": pop}).to_csv(DATA / "figure4_content.csv", index=False)


def fig5():
    warm = json.load(open(ROOT / "data/processed/v1.1/matrix_completion_random_rank1.json"))
    cold = json.load(open(ROOT / "data/processed/v1.1/matrix_completion_cold.json"))
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.8))
    ax = axes[0]
    vals = [warm["coverage"]*100, cold["coverage"]*100]
    bars = ax.bar(["Warm random", "Disease-cold"], vals, color=[BLUE, RED], width=0.55)
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+3, f"{v:.1f}%", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(0, 110); ax.set_ylabel("Supported test pairs (%)")
    ax.set_title("A  Test-pair coverage", loc="left")

    ax = axes[1]
    vals = [warm["macro_mrr"], 0.0]
    bars = ax.bar(["Warm random", "Disease-cold"], vals, color=[BLUE, RED], width=0.55)
    ax.text(bars[0].get_x()+bars[0].get_width()/2, vals[0]+0.004, f"{vals[0]:.4f}", ha="center", va="bottom", fontsize=8)
    ax.text(bars[1].get_x()+bars[1].get_width()/2, 0.025, "not defined\n(0 supported)", ha="center", va="bottom", fontsize=7.5, color=RED)
    ax.set_ylim(0, 0.14); ax.set_ylabel("Macro MRR")
    ax.set_title("B  Ranking performance", loc="left")
    fig.suptitle("", x=0.01, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, "Figure5_matrix_completion")
    pd.DataFrame({"control": ["warm_random", "disease_cold"], "coverage": [warm["coverage"], cold["coverage"]], "mrr": [warm["macro_mrr"], np.nan]}).to_csv(DATA / "figure5_matrix.csv", index=False)


def fig6():
    d = pd.read_csv(ROOT / "data/processed/v1.1/graphsage_per_disease_predictions.csv")
    diff = d["graphsage"] - d["popularity"]
    mean = float(diff.mean())
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw={"width_ratios": [1.2, 1]})
    ax = axes[0]
    ax.hist(diff, bins=32, color=BLUE, alpha=0.85, edgecolor="white", linewidth=0.4)
    ax.axvline(0, color=GREY, linewidth=0.9)
    ax.axvline(mean, color=RED, linewidth=1.2)
    ax.set_xlabel("Per-disease MRR difference (GraphSAGE − popularity)")
    ax.set_ylabel("Diseases")
    ax.set_title("A  Distribution of paired differences", loc="left")
    ax.text(mean, ax.get_ylim()[1]*0.92, f"mean = {mean:.4f}", color=RED, ha="left", va="top", fontsize=7.5)

    ax = axes[1]
    ax.scatter(d["popularity"], d["graphsage"], s=8, color=BLUE, alpha=0.55, edgecolors="none")
    lim = [0, max(d["popularity"].max(), d["graphsage"].max())*1.05]
    ax.plot(lim, lim, color=GREY, linestyle="--", linewidth=0.9)
    ax.set_xlim(lim); ax.set_ylim(lim)
    ax.set_xlabel("Popularity MRR")
    ax.set_ylabel("GraphSAGE MRR")
    ax.set_title("B  Per-disease agreement", loc="left")
    fig.suptitle("", x=0.01, ha="left")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    save(fig, "Figure6_graphsage")
    pd.DataFrame({"disease": d["disease"], "popularity": d["popularity"], "graphsage": d["graphsage"],
                  "difference": diff}).to_csv(DATA / "figure6_graphsage.csv", index=False)


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6()
    print("wrote figures to", OUT)
