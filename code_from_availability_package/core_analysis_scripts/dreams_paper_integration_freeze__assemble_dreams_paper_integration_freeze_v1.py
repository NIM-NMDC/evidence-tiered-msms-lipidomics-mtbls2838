#!/usr/bin/env python
"""Assemble the frozen DreaMS paper-integration package.

The package is a reporting artifact only. It does not train, evaluate locked
tests, or promote any DreaMS model. It consolidates the DreaMS role as a
paper-class candidate-trait consistency layer.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


PUBLIC_INTERPRETATION = {
    "PE_negative": "public candidate-trait subset with performance caution",
    "PG_negative": "small public diagnostic",
    "PE_positive": "sanity check only",
    "PC_positive": "sanity check only",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def copy_file(src: Path, dst_dir: Path, new_name: str | None = None) -> Path:
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / (new_name or src.name)
    shutil.copy2(src, dst)
    return dst


def build_public_benchmark(domain_gap: pd.DataFrame) -> pd.DataFrame:
    public = domain_gap[domain_gap["domain"] == "public_subset"].copy()
    rows = []
    for _, row in public.iterrows():
        face = row["face_key"]
        rows.append(
            {
                "face": face,
                "public_n": int(row["n_records"]),
                "source_count": int(row["n_sources"]),
                "DB_bucket_count": int(row["n_db_buckets"]),
                "best_model": row["selected_public_best_model"],
                "accuracy": float(row["selected_model_accuracy"]),
                "within1": float(row["selected_model_within1"]),
                "MAE": float(row["selected_model_MAE"]),
                "severe_error_ge2": int(row["selected_model_severe_ge2"]),
                "high_confidence_severe_error": int(row["selected_model_high_conf_severe"]),
                "interpretation": PUBLIC_INTERPRETATION.get(face, "diagnostic"),
                "claim_boundary": "candidate_trait_consistency_only_not_release_model",
            }
        )
    order = {"PE_negative": 0, "PG_negative": 1, "PE_positive": 2, "PC_positive": 3}
    out = pd.DataFrame(rows)
    out["order"] = out["face"].map(order).fillna(99)
    return out.sort_values("order").drop(columns=["order"])


def manuscript_section() -> str:
    return """# DreaMS as a Paper-Class Candidate-Trait Consistency Layer

## Intended Role

We used DreaMS as a paper-class candidate-trait consistency layer rather than as a released lipid annotation model. The purpose of this module is to ask whether selected MS/MS spectra express learned spectral traits consistent with lipid-candidate double-bond annotations in the lipid classes most relevant to the study.

This module is not used to confirm molecular identity, to define Q1 abundance drivers, or to provide release-grade exact double-bond annotation across all lipid classes. Driver status remains determined by Experiment9Q/Q1 MS1 abundance anchoring.

## Scope Governance

We evaluated DreaMS by lipid class, ion mode, evidence tier, source provenance, and public reproducibility status. Faces with external experimental support were treated as conditional candidate-trait faces. Small, sparse, or permission-limited faces were treated as diagnostic. Faces lacking external experimental MS/MS evidence were marked out-of-scope or abstain for exact DB prediction.

No locked test was opened for this paper-class DreaMS module. No model was released. Public-only subsets are reported separately from full restricted faces to avoid overstating reproducibility.

## Main Application: PE Negative and Experiment9Q

The strongest link between DreaMS and the scientific analysis is the PE-negative Experiment9Q/Q1 case set. Q1 PE high-driver spectra and matched LMG1810 PE non-driver controls are both high-DB-like by DreaMS prediction and by lipid-candidate annotation. This supports high-DB PE spectral-trait consistency. It does not show that DreaMS identifies the abundance drivers; Q1 MS1 abundance anchoring determines driver status.

## Public Benchmark Boundary

The public-only benchmark narrows the claim. The PE-negative public subset is the largest reproducible subset but shows moderate performance and should be interpreted with caution. The PG-negative public subset is promising but small. PE-positive and PC-positive public subsets are sanity checks only.

## Claim Boundary

Allowed claim: DreaMS supports paper-class candidate-trait consistency in selected faces, especially PE-negative high-DB spectra connected to Experiment9Q/Q1.

Not allowed: DreaMS confirms molecular identities; DreaMS proves PE driver mechanism; DreaMS is release-grade for PE negative; DreaMS covers all paper lipid classes; positive-ion DreaMS supports main exact-DB claims.
"""


def freeze_report(public_table: pd.DataFrame, source_dir: Path) -> str:
    rows = "\n".join(
        f"| {r.face} | {r.public_n} | {r.source_count} | {r.DB_bucket_count} | {r.best_model} | {r.within1:.3f} | {r.interpretation} |"
        for r in public_table.itertuples(index=False)
    )
    return f"""# DreaMS Paper Integration Freeze v1

Generated: {datetime.now(timezone.utc).isoformat(timespec="seconds")}

Source package: `{source_dir}`

## Frozen Role

DreaMS is frozen for the current manuscript as a **paper-class candidate-trait consistency layer**.

It is not a release-grade lipid annotation model, not confirmed molecular identity evidence, not a PE driver classifier, and not a universal exact-DB annotator for all paper lipid classes.

## Execution Boundary

- No training was performed.
- No locked test was opened.
- Public-only subsets are used for reproducible cautionary reporting.
- Full restricted faces remain internal diagnostic / aggregate-with-caveat unless permissions are resolved.

## Public-Only Benchmark Summary

| Face | Public n | Sources | DB buckets | Best model | Within-1 | Interpretation |
|---|---:|---:|---:|---|---:|---|
{rows}

## Manuscript Placement

Recommended section title: `DreaMS as a paper-class candidate-trait consistency layer`.

Recommended main/strong supplement figure: `PE_negative_Q1_layer_decomposition_figure_final_v1`.

Recommended supplementary tables:

- `Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv`
- `Supplementary_Table_DreaMS_paper_class_model_scope.tsv`

## Final Caption Boundary

DreaMS and candidate annotations support high-DB PE spectral-trait consistency in both Q1 PE high-drivers and matched PE controls; Q1 abundance anchoring determines driver status. The figure does not claim molecular identity confirmation, DreaMS driver specificity, absolute quantification, or release-grade lipid structural annotation.
"""


def assemble(source_dir: Path, output_dir: Path, knowledge_dir: Path | None) -> None:
    source_dir = source_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    domain_gap_path = source_dir / "paper_class_public_vs_full_domain_gap_audit.tsv"
    domain_gap = pd.read_csv(domain_gap_path, sep="\t")
    public_table = build_public_benchmark(domain_gap)

    outputs: list[Path] = []
    public_table_path = output_dir / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv"
    public_table.to_csv(public_table_path, sep="\t", index=False)
    outputs.append(public_table_path)

    manuscript_path = output_dir / "DREAMS_MANUSCRIPT_SECTION_DRAFT_V1.md"
    write_text(manuscript_path, manuscript_section())
    outputs.append(manuscript_path)

    report_path = output_dir / "DREAMS_PAPER_INTEGRATION_FREEZE_V1_REPORT.md"
    write_text(report_path, freeze_report(public_table, source_dir))
    outputs.append(report_path)

    for name in [
        "DREAMS_PAPER_CLASS_MODEL_SELECTION_POLICY_V1.md",
        "PAPER_CLASS_PUBLIC_VS_FULL_GOVERNANCE_V1_REPORT.md",
        "paper_class_public_vs_full_domain_gap_report.md",
        "paper_class_public_vs_full_domain_gap_audit.tsv",
        "PE_negative_public_error_direction_audit.tsv",
        "PE_negative_Q1_layer_decomposition_caption_final_v1.md",
        "PE_negative_Q1_layer_decomposition_figure_final_v1.pdf",
        "PE_negative_Q1_layer_decomposition_figure_final_v1.png",
        "PE_negative_Q1_layer_decomposition_figure_final_v1_summary.tsv",
        "Supplementary_Table_DreaMS_paper_class_model_scope.tsv",
        "paper_class_conditional_faces_license_resolution_tracker.tsv",
    ]:
        src = source_dir / name
        if src.exists():
            outputs.append(copy_file(src, output_dir))

    index = """# DreaMS Paper Integration Freeze v1 Index

Use this directory for manuscript integration. This is a reporting freeze, not a model release.

## Start Here

1. `DREAMS_PAPER_INTEGRATION_FREEZE_V1_REPORT.md`
2. `DREAMS_MANUSCRIPT_SECTION_DRAFT_V1.md`
3. `PE_negative_Q1_layer_decomposition_figure_final_v1.pdf`
4. `Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv`
5. `Supplementary_Table_DreaMS_paper_class_model_scope.tsv`

## Non-Negotiable Boundary

DreaMS supports candidate-trait consistency only. It does not confirm molecular identity, determine Q1 driver status, or provide a released paper-class lipid annotation model.
"""
    index_path = output_dir / "README_INDEX.md"
    write_text(index_path, index)
    outputs.append(index_path)

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_dir": str(source_dir),
        "output_dir": str(output_dir),
        "no_training_performed": True,
        "locked_test_status": "closed_not_evaluated",
        "role": "paper_class_candidate_trait_consistency_layer",
        "not_release_model": True,
        "outputs": [
            {
                "path": str(path),
                "sha256": sha256(path),
                "bytes": path.stat().st_size,
            }
            for path in sorted(outputs)
        ],
    }
    manifest_path = output_dir / "DREAMS_PAPER_INTEGRATION_FREEZE_V1_MANIFEST.json"
    write_text(manifest_path, json.dumps(manifest, indent=2, ensure_ascii=False))

    if knowledge_dir is not None:
        knowledge_dir.mkdir(parents=True, exist_ok=True)
        for path in outputs + [manifest_path]:
            copy_file(path, knowledge_dir)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--knowledge-dir", type=Path)
    args = parser.parse_args()
    assemble(args.source_dir, args.output_dir, args.knowledge_dir)


if __name__ == "__main__":
    main()
