"""Run parser-corrected trait lock artifacts for combined lipid candidates."""

from __future__ import annotations

import argparse
import json

from modules.parser_corrected_trait_lock import run_parser_corrected_trait_lock


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="YAML config for parser-corrected trait lock")
    args = parser.parse_args()
    manifest = run_parser_corrected_trait_lock(args.config)
    print(
        json.dumps(
            {
                "status": "pass"
                if manifest["unit_test_status"]["all_passed"]
                and manifest["semantic_validation_status"]["all_passed"]
                else "fail",
                "output_dir": manifest["output_dir"],
                "manifest": manifest["artifacts"]["parser_corrected_manifest"]["path"],
                "unit_tests": manifest["artifacts"]["parser_unit_tests"]["path"],
                "semantic_validation": manifest["artifacts"]["parser_corrected_semantic_validation"]["path"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
