"""Run publication-hardening experiments for MTBLS2838 Experiment 7."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from modules.experiment7_publication_hardening import (
    audit_embedded_mgf_delta,
    build_evidence_funnel,
    build_lmg1810_failure_taxonomy,
    build_scientific_signal_hardening,
    export_final_with_embedded_ids,
    recompute_candidate_conditioned_delta,
    run_retrieval_scaling_experiment,
    write_publication_hardening_summary,
)


DEFAULT_ROOT = Path(r"E:\Claude\pipeline2_full_new_lsh_20260601")
DEFAULT_H5 = Path(r"D:\MSData\MTBLS2838\True\D01-AI-usable\final.h5")
DEFAULT_SAMPLE_META = DEFAULT_ROOT / "scientific_signal_reproduction_experiment" / "scientific_signal_sample_features.tsv"
DEFAULT_OUTPUT = DEFAULT_ROOT / "experiment7_publication_hardening"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-dir", default=str(DEFAULT_ROOT))
    parser.add_argument("--h5-path", default=str(DEFAULT_H5))
    parser.add_argument("--sample-metadata", default=str(DEFAULT_SAMPLE_META))
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--skip-export", action="store_true")
    parser.add_argument("--skip-retrieval-scaling", action="store_true")
    parser.add_argument("--train-subsample", type=int, default=3000)
    parser.add_argument("--full-test-subsample", type=int, default=200000)
    parser.add_argument("--repeated-test-subsample", type=int, default=500)
    parser.add_argument("--seed-start", type=int, default=1)
    parser.add_argument("--seed-end", type=int, default=50)
    args = parser.parse_args()

    root = Path(args.root_dir)
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    embedded_mgf = root / "output" / "final_with_ids.mgf"
    reports = []

    if not args.skip_export:
        print("[1/7] Exporting embedded-ID MGF")
        reports.append(
            export_final_with_embedded_ids(
                h5_path=args.h5_path,
                sample_metadata_path=args.sample_metadata,
                output_mgf=embedded_mgf,
            )
        )
    else:
        print("[1/7] Skipping embedded-ID MGF export")

    print("[2/7] Auditing embedded-ID MGF delta")
    reports.append(
        audit_embedded_mgf_delta(
            embedded_mgf=embedded_mgf,
            sidecar_path=root / "experiment7_rigorous_complete" / "spectrum_linkage_index.tsv",
            output_dir=output,
        )
    )

    print("[3/7] Recomputing candidate-conditioned metric delta")
    reports.append(
        recompute_candidate_conditioned_delta(
            eval_cases_path=root / "deployment_ood_baseline_experiment" / "deployment_ood_baseline_eval_cases.tsv",
            previous_metrics_path=root / "experiment7_robustness_checks" / "candidate_conditioned_retrieval_metrics.tsv",
            output_dir=output,
        )
    )

    if not args.skip_retrieval_scaling:
        print("[4/7] Running full-test and repeated-seed retrieval scaling")
        reports.append(
            run_retrieval_scaling_experiment(
                root_dir=root,
                output_dir=output / "retrieval_scaling",
                train_subsample=args.train_subsample,
                full_test_subsample=args.full_test_subsample,
                repeated_test_subsample=args.repeated_test_subsample,
                seed_start=args.seed_start,
                seed_end=args.seed_end,
            )
        )
    else:
        print("[4/7] Skipping retrieval scaling")

    full_cases = output / "retrieval_scaling" / "retrieval_full_test_cases.tsv"
    if full_cases.is_file():
        print("[5/7] Building LMG1810 failure taxonomy")
        reports.append(
            build_lmg1810_failure_taxonomy(
                full_cases_path=full_cases,
                candidate_topk_path=root / "output" / "candidate_topk.tsv",
                output_dir=output / "failure_taxonomy",
            )
        )
    else:
        print("[5/7] Skipping failure taxonomy because full cases are not present")

    print("[6/7] Building scientific signal hardening tables")
    reports.append(build_scientific_signal_hardening(root_dir=root, output_dir=output / "scientific_signal_hardening"))

    print("[7/7] Building publication evidence funnel")
    reports.append(build_evidence_funnel(root_dir=root, output_dir=output / "evidence_funnel"))

    write_publication_hardening_summary(output, reports)
    final_report = {
        "status": "pass" if all(r.get("status") in {"pass", "warn"} for r in reports) else "fail",
        "reports": reports,
        "summary_md": str(output / "publication_hardening_summary.md"),
    }
    (output / "publication_hardening_report.json").write_text(
        json.dumps(final_report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(final_report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

