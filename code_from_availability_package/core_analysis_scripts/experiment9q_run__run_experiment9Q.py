#!/usr/bin/env python
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def run(cmd):
    print("\n$", " ".join(cmd))
    subprocess.check_call(cmd)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--skip-xic", action="store_true", help="Skip expensive XIC extraction if candidate_xic_peak_area.tsv already exists")
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    py = sys.executable
    run([py, str(root / "scripts" / "00_prepare_quant_targets.py"), "--config", args.config])
    if not args.skip_xic:
        run([py, str(root / "scripts" / "01_extract_xic_peak_area.py"), "--config", args.config])
    run([py, str(root / "scripts" / "02_blank_qc_correct.py"), "--config", args.config])
    run([py, str(root / "scripts" / "03_compute_trait_abundance_metrics.py"), "--config", args.config])
    run([py, str(root / "scripts" / "04_compare_q0_q1_q2_q3.py"), "--config", args.config])
    run([py, str(root / "scripts" / "05_plot_quant_anchor.py"), "--config", args.config])


if __name__ == "__main__":
    main()
