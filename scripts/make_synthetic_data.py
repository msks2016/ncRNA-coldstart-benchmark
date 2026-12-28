#!/usr/bin/env python3
"""Write the synthetic smoke-test dataset."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ncrna_bench.demo import generate_demo


if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else "data/demo"
    paths = generate_demo(outdir)
    for key, value in paths.items():
        print(f"{key}: {value}")
