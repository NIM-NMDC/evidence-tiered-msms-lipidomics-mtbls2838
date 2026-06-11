"""Run the complete rigorous Experiment 7 reporting layer."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from modules.experiment7_rigorous_complete import run_rigorous_complete_experiment7


DEFAULT_ROOT = Path(r"E:\Claude\pipeline2_full_new_lsh_20260601")
DEFAULT_OUTPUT = DEFAULT_ROOT / "experiment7_rigorous_complete"
DEFAULT_H5 = Path(r"D:\MSData\MTBLS2838\True\D01-AI-usable\final.h5")
DEFAULT_SETTINGS = Path(
    r"E:\Claude\A4\MTBLS2838\AI-Usable\Pipeline2\src\settings_full_new_finalh5_experiment7_20260601.yaml"
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-dir", default=str(DEFAULT_ROOT))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--h5-path", default=str(DEFAULT_H5))
    parser.add_argument("--settings-path", default=str(DEFAULT_SETTINGS))
    args = parser.parse_args()

    report = run_rigorous_complete_experiment7(
        root_dir=args.root_dir,
        output_dir=args.output_dir,
        h5_path=args.h5_path,
        settings_path=args.settings_path,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

