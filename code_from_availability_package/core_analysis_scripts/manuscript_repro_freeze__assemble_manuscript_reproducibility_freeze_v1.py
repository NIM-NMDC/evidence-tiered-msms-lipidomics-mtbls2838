#!/usr/bin/env python
"""Assemble manuscript-level claim/evidence and reproducibility freeze.

This is a reporting/governance freeze. It does not run new analyses, train
models, open locked tests, or promote candidate labels to confirmed truth.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

import pandas as pd


ROOT = Path(r"E:\Claude")
PROJECT = ROOT / "A4" / "MTBLS2838" / "AI-Usable"
P2_OUT = PROJECT / "Pipeline2" / "output" / "MTBLS2838"

Q1_LOCK = P2_OUT / "experiment9Q_AE1409_LMG1810_blank_all" / "Experiment9Q_Q1_v1_lock"
Q1_MAIN = P2_OUT / "experiment9Q_AE1409_LMG1810_blank_all"
ACTIVE_GENERAL = (
    P2_OUT
    / "library_branch_comparison_latest_lsh_AE1409_LMG1810"
    / "active_general_v1_20260603"
)
NEWFILTER = P2_OUT / "full_library_comparison_newfilter_20260603"
DREAMS_FREEZE = (
    ROOT
    / "generated_libraries"
    / "paper_class_scope_hardening_v1_20260609"
    / "DREAMS_PAPER_INTEGRATION_FREEZE_V1"
)
PAPER_CLASS_POOL = ROOT / "generated_libraries" / "paper_class_candidate_pool_build_v1_20260609"

HASH_LIMIT_BYTES = 100 * 1024 * 1024


@dataclass(frozen=True)
class Artifact:
    artifact_id: str
    layer: str
    path: Path
    role: str
    public_or_restricted: str = "internal"
    notes: str = ""


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def maybe_hash(path: Path) -> str:
    if not path.exists() or not path.is_file():
        return ""
    if path.stat().st_size > HASH_LIMIT_BYTES:
        return f"not_hashed_over_{HASH_LIMIT_BYTES}_bytes"
    return sha256(path)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def copy_if_exists(src: Path, dst_dir: Path) -> Path | None:
    if not src.exists():
        return None
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    shutil.copy2(src, dst)
    return dst


def claim_rows() -> list[dict[str, str]]:
    return [
        {
            "claim_id": "C01",
            "claim_text": "The latest Pipeline1 AI-usable export provides 830,423 query MS/MS spectra for downstream candidate retrieval.",
            "evidence_layer": "Pipeline1/Pipeline2 linkage",
            "primary_result": "ml_ready_query_count = 830,423 in final_with_ids MGF retrieval comparison.",
            "supporting_experiments": "newfilter full Pipeline1 retrieval comparison",
            "allowed_wording": "latest Pipeline1/Pipeline2 query layer contains 830,423 auditable spectra",
            "forbidden_wording": "all 830,423 spectra have strict molecular truth",
            "figure_panel": "Figure 1 evidence workflow",
            "supplement_table": "data_manifest.tsv",
            "evidence_strength": "strong",
            "remaining_risk": "query layer is AI-usable spectra, not uniform evidence depth",
            "primary_artifact": str(NEWFILTER / "FULL_PIPELINE1_LIBRARY_RETRIEVAL_COMPARISON_20260603.md"),
        },
        {
            "claim_id": "C02",
            "claim_text": "LMG1810 is a harder strict spectral retrieval domain than AE1409 under the fixed latest-LSH query set.",
            "evidence_layer": "strict retrieval candidate branch",
            "primary_result": "active general V1.0 threshold rate: AE1409 43.75%, LMG1810 37.18%; combined threshold rate: AE1409 48.47%, LMG1810 43.17%.",
            "supporting_experiments": "Active General Retrieval Library V1.0 rerun",
            "allowed_wording": "LMG1810 shows lower candidate retrieval threshold pass rates than AE1409",
            "forbidden_wording": "LMG1810 molecules are definitively absent from the library",
            "figure_panel": "Figure 2 retrieval/scientific-signal separation",
            "supplement_table": "active_general_v1_summary",
            "evidence_strength": "strong",
            "remaining_risk": "retrieval hits are candidates; decoy proxy indicates raw cosine is not strict truth",
            "primary_artifact": str(ACTIVE_GENERAL / "ACTIVE_GENERAL_V1_RERUN_SUMMARY_20260603.md"),
        },
        {
            "claim_id": "C03",
            "claim_text": "Dual-branch retrieval expands lipid trait candidate coverage beyond the general spectral retrieval branch.",
            "evidence_layer": "dual-branch candidate system",
            "primary_result": "combined availability ~90%; extension-only gain AE1409 3.64%, LMG1810 4.59%; lipid class coverage 56-57.",
            "supporting_experiments": "active general V1.0 combined branch layered analysis",
            "allowed_wording": "dual-branch strategy increases candidate trait coverage",
            "forbidden_wording": "extension-only candidates are confirmed molecular identifications",
            "figure_panel": "Figure 3 dual-branch trait expansion",
            "supplement_table": "combined_branch_overlap_summary.tsv",
            "evidence_strength": "strong",
            "remaining_risk": "lipid trait V0.8 is in-silico candidate evidence, not confirmed identity",
            "primary_artifact": str(ACTIVE_GENERAL / "ACTIVE_GENERAL_V1_RERUN_SUMMARY_20260603.md"),
        },
        {
            "claim_id": "C04",
            "claim_text": "Parser-corrected lipid trait evidence supports higher candidate double-bond traits in LMG1810.",
            "evidence_layer": "parser-corrected lipid trait branch",
            "primary_result": "weighted DB AE1409 2.7057 vs LMG1810 2.8415; high-total-DB fraction AE1409 0.1341 vs LMG1810 0.1613.",
            "supporting_experiments": "parser-corrected trait lock and active general V1.0 summary",
            "allowed_wording": "candidate-tier DB traits are directionally higher in LMG1810",
            "forbidden_wording": "confirmed total molecular double bonds are higher for all LMG1810 lipids",
            "figure_panel": "Figure 3/4 trait signal",
            "supplement_table": "parser_corrected_semantic_validation.tsv",
            "evidence_strength": "medium_strong",
            "remaining_risk": "trait branch remains candidate-tier and class-sensitive",
            "primary_artifact": str(ACTIVE_GENERAL / "ACTIVE_GENERAL_V1_RERUN_SUMMARY_20260603.md"),
        },
        {
            "claim_id": "C05",
            "claim_text": "Experiment9Q/Q1 abundance anchoring supports a blank-aware LMG1810-higher mean DB / unsaturation signal.",
            "evidence_layer": "Q1 blank-aware MS1 XIC relative abundance anchoring",
            "primary_result": "target-specific blank-subtracted abundance-weighted mean DB delta +0.7215, 95% CI 0.2110 to 1.3374; UI delta +0.0155, 95% CI 0.0033 to 0.0299.",
            "supporting_experiments": "Experiment9Q Q1-v1 lock; target-specific blank correction; bootstrap",
            "allowed_wording": "Q1 supports blank-aware relative abundance-anchored DB/UI signal in LMG1810",
            "forbidden_wording": "Q1 is Holm-style absolute quantification or confirmed molecular abundance",
            "figure_panel": "Figure 4 Experiment9Q quantitative anchoring",
            "supplement_table": "target_blank_subtracted_deployment_bootstrap_contrast.tsv",
            "evidence_strength": "medium_strong",
            "remaining_risk": "Q1 target set is a high-constraint subset, not full lipidome quantification",
            "primary_artifact": str(Q1_MAIN / "target_blank_subtracted_deployment_bootstrap_contrast.tsv"),
        },
        {
            "claim_id": "C06",
            "claim_text": "Experiment9Q/Q1 mean-DB signal is PE-driver dominated rather than class-universal.",
            "evidence_layer": "Q1 risk closure and PE dossier governance",
            "primary_result": "drop_all_7_PE_high_drivers reduces mean-DB delta to +0.4217 with CI crossing zero; all 7 PE dossiers pass candidate-trait review.",
            "supporting_experiments": "Q1-v1 lock; skeptical reviewer sensitivity; PE expert review",
            "allowed_wording": "current Q1 mean-DB signal is PE-driver dominated",
            "forbidden_wording": "PE mechanism is confirmed or PE molecular identities are confirmed",
            "figure_panel": "Figure 5 PE-driver evidence closure",
            "supplement_table": "q1_pe_skeptical_reviewer_sensitivity.tsv",
            "evidence_strength": "strong",
            "remaining_risk": "PE evidence remains candidate-trait and abundance-anchored, not identity-confirmed",
            "primary_artifact": str(Q1_LOCK / "EXPERIMENT9Q_Q1_V1_LOCK_REPORT_20260604.md"),
        },
        {
            "claim_id": "C07",
            "claim_text": "PUFA-chain-like fraction diverges from mean DB/UI and should remain a secondary metric.",
            "evidence_layer": "Q1 trait decomposition",
            "primary_result": "target-specific blank-subtracted PUFA-chain-like fraction delta -0.2660, 95% CI -0.3951 to -0.1323.",
            "supporting_experiments": "Experiment9Q Q1-v1 lock; chain-level PUFA split",
            "allowed_wording": "PUFA-chain-like fraction is a divergent secondary metric",
            "forbidden_wording": "LMG1810 has confirmed higher PUFA abundance than AE1409",
            "figure_panel": "Figure 4 direction matrix",
            "supplement_table": "trait_abundance_direction_matrix.tsv",
            "evidence_strength": "strong_boundary",
            "remaining_risk": "PUFA-like semantics require chain-level parser and should not be equated with confirmed PUFA abundance",
            "primary_artifact": str(Q1_MAIN / "target_blank_subtracted_deployment_bootstrap_contrast.tsv"),
        },
        {
            "claim_id": "C08",
            "claim_text": "DreaMS supports PE-negative high-DB candidate-trait consistency in the Q1 case set.",
            "evidence_layer": "DreaMS candidate-trait consistency layer",
            "primary_result": "Q1 PE high-driver and matched LMG1810 PE controls both show DreaMS high-DB rate 1.0 and candidate high-DB rate 1.0.",
            "supporting_experiments": "DreaMS paper integration freeze v1; PE-Q1 layer decomposition figure",
            "allowed_wording": "DreaMS supports high-DB PE spectral-trait consistency",
            "forbidden_wording": "DreaMS confirms molecular identity or determines driver status",
            "figure_panel": "Figure 6 DreaMS PE-Q1 layer decomposition",
            "supplement_table": "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv",
            "evidence_strength": "medium",
            "remaining_risk": "DreaMS is non-release; PE negative public subset performance is moderate and cautionary",
            "primary_artifact": str(DREAMS_FREEZE / "DREAMS_PAPER_INTEGRATION_FREEZE_V1_REPORT.md"),
        },
        {
            "claim_id": "C09_FORBIDDEN",
            "claim_text": "DreaMS confirms PE molecular identity or PE driver mechanism.",
            "evidence_layer": "forbidden_overclaim",
            "primary_result": "No supporting evidence; explicitly blocked by model card and Q1 boundary.",
            "supporting_experiments": "DreaMS freeze; Q1 claim boundary",
            "allowed_wording": "not applicable",
            "forbidden_wording": "DreaMS confirms molecular identity; DreaMS proves PE driver mechanism",
            "figure_panel": "none",
            "supplement_table": "model scope table",
            "evidence_strength": "forbidden",
            "remaining_risk": "must be policed during manuscript drafting",
            "primary_artifact": str(DREAMS_FREEZE / "DREAMS_PAPER_CLASS_MODEL_SELECTION_POLICY_V1.md"),
        },
        {
            "claim_id": "C10_FORBIDDEN",
            "claim_text": "Positive-ion exact DB model is release-grade for paper-class lipid annotation.",
            "evidence_layer": "forbidden_overclaim",
            "primary_result": "No release; multiple positive-ion DB models remain governance/development only.",
            "supporting_experiments": "DreaMS model scope governance; positive-ion DB repair governance",
            "allowed_wording": "positive-ion exact DB remains out of main strong claims",
            "forbidden_wording": "positive-ion DreaMS exact DB is release-grade",
            "figure_panel": "none",
            "supplement_table": "DreaMS paper-class model scope",
            "evidence_strength": "forbidden",
            "remaining_risk": "do not use positive-ion exact DB for main ecological claims",
            "primary_artifact": str(DREAMS_FREEZE / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv"),
        },
    ]


def figure_rows() -> list[dict[str, str]]:
    return [
        {
            "figure_id": "Figure_1",
            "title": "Evidence-tiered MS/MS lipid structural-trait workflow",
            "main_message": "Pipeline1 latest-LSH spectra flow into strict retrieval, lipid trait branch, Q1 abundance anchoring, DreaMS consistency, and governance layers.",
            "primary_inputs": "pipeline1_latest_full_final_with_ids.mgf; claim_evidence_matrix",
            "status": "design_ready",
            "recommended_panels": "workflow; evidence tiers; non-truth boundaries",
        },
        {
            "figure_id": "Figure_2",
            "title": "Strict retrieval and scientific signal are separable evidence layers",
            "main_message": "LMG1810 has lower retrieval threshold rates than AE1409 while trait signal remains visible.",
            "primary_inputs": "ACTIVE_GENERAL_V1_RERUN_SUMMARY_20260603.md",
            "status": "data_ready",
            "recommended_panels": "retrieval rates; candidate availability; evidence funnel; trait signal",
        },
        {
            "figure_id": "Figure_3",
            "title": "Dual-branch retrieval expands lipid candidate-trait coverage",
            "main_message": "General strict retrieval and lipid-specific trait branch form complementary candidate layers.",
            "primary_inputs": "combined branch layered outputs; parser-corrected lock",
            "status": "data_ready",
            "recommended_panels": "branch overlap; extension-only gain; DB evidence; parser-corrected class signal",
        },
        {
            "figure_id": "Figure_4",
            "title": "Experiment9Q Q1 quantitative anchoring",
            "main_message": "Q1 supports LMG1810-higher mean DB/UI while PUFA-chain-like fraction diverges.",
            "primary_inputs": "Experiment9Q_Q1_v1_lock publication figures/tables",
            "status": "figure_ready",
            "recommended_panels": "Q0/Q1 matrix; bootstrap; hardening; PE-excluded sensitivity",
        },
        {
            "figure_id": "Figure_5",
            "title": "PE-driver evidence closure",
            "main_message": "The Q1 mean-DB signal is PE-driver dominated and supported by PE dossiers, blank/decoy/XIC, and AE1409 non-detection audit.",
            "primary_inputs": "Experiment9Q_Q1_v1_lock; PE_7_dossier",
            "status": "figure_ready",
            "recommended_panels": "PE 7 checklist; fragment support; XIC/blank/decoy; AE1409 non-detection",
        },
        {
            "figure_id": "Figure_6",
            "title": "DreaMS paper-class candidate-trait consistency",
            "main_message": "DreaMS supports PE high-DB spectral-trait consistency; Q1 abundance anchoring determines driver status.",
            "primary_inputs": "DREAMS_PAPER_INTEGRATION_FREEZE_V1",
            "status": "figure_ready_or_extended_data",
            "recommended_panels": "PE-Q1 layer decomposition; public-only benchmark; model scope table",
        },
    ]


def artifact_rows() -> list[Artifact]:
    return [
        Artifact("pipeline1_latest_full_final_with_ids_mgf", "Pipeline1/Pipeline2 linkage", NEWFILTER / "pipeline1_latest_full_final_with_ids.mgf", "830,423 query spectra MGF", "restricted_large"),
        Artifact("newfilter_full_retrieval_report", "strict retrieval", NEWFILTER / "FULL_PIPELINE1_LIBRARY_RETRIEVAL_COMPARISON_20260603.md", "full Pipeline1 retrieval comparison"),
        Artifact("newfilter_full_retrieval_summary", "strict retrieval", NEWFILTER / "full_pipeline1_library_retrieval_comparison_summary.tsv", "branch comparison metrics"),
        Artifact("active_general_v1_summary", "retrieval and trait", ACTIVE_GENERAL / "ACTIVE_GENERAL_V1_RERUN_SUMMARY_20260603.md", "active general V1 rerun summary"),
        Artifact("combined_branch_overlap_summary", "dual branch", ACTIVE_GENERAL / "combined" / "layered_analysis" / "combined_branch_overlap_summary.tsv", "dual-branch overlap"),
        Artifact("combined_lipid_trait_layer", "dual branch", ACTIVE_GENERAL / "combined" / "layered_analysis" / "combined_lipid_trait_evidence_layer.tsv", "lipid trait evidence layer"),
        Artifact("parser_corrected_manifest", "trait parser", ACTIVE_GENERAL / "combined" / "parser_corrected_lock" / "combined_candidate_hardening_parser_corrected_manifest.json", "parser-corrected lock manifest"),
        Artifact("parser_unit_tests", "trait parser", ACTIVE_GENERAL / "combined" / "parser_corrected_lock" / "lipid_parser_unit_tests.tsv", "parser unit tests"),
        Artifact("q1_lock_report", "Experiment9Q Q1", Q1_LOCK / "EXPERIMENT9Q_Q1_V1_LOCK_REPORT_20260604.md", "Q1-v1 lock report"),
        Artifact("q1_claim_boundary", "Experiment9Q Q1", Q1_LOCK / "q1_final_claim_boundary.md", "Q1 final claim boundary"),
        Artifact("q1_manifest", "Experiment9Q Q1", Q1_LOCK / "experiment9Q_Q1_v1_manifest.json", "Q1-v1 manifest"),
        Artifact("q1_target_blank_bootstrap", "Experiment9Q Q1", Q1_MAIN / "target_blank_subtracted_deployment_bootstrap_contrast.tsv", "target-specific blank bootstrap contrast"),
        Artifact("q1_skeptical_sensitivity", "Experiment9Q Q1", Q1_LOCK / "q1_pe_skeptical_reviewer_sensitivity.tsv", "PE skeptical sensitivity"),
        Artifact("q1_risk_closure_figure", "Experiment9Q Q1", Q1_LOCK / "experiment9Q_risk_closure_figure_v2.pdf", "Q1 risk closure figure"),
        Artifact("dreams_integration_report", "DreaMS", DREAMS_FREEZE / "DREAMS_PAPER_INTEGRATION_FREEZE_V1_REPORT.md", "DreaMS paper integration freeze"),
        Artifact("dreams_pe_q1_figure", "DreaMS", DREAMS_FREEZE / "PE_negative_Q1_layer_decomposition_figure_final_v1.pdf", "PE-Q1 DreaMS layer decomposition"),
        Artifact("dreams_public_benchmark", "DreaMS", DREAMS_FREEZE / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv", "public-only DreaMS benchmark"),
        Artifact("dreams_scope_table", "DreaMS", DREAMS_FREEZE / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv", "DreaMS model scope table"),
    ]


def code_artifacts() -> list[Artifact]:
    return [
        Artifact("experiment7_runner", "code", PROJECT / "Pipeline2" / "src" / "run_rigorous_complete_experiment7.py", "Experiment7 rigorous runner"),
        Artifact("experiment7_publication_hardening", "code", PROJECT / "Pipeline2" / "src" / "run_experiment7_publication_hardening.py", "Experiment7 hardening runner"),
        Artifact("parser_corrected_trait_lock", "code", PROJECT / "Pipeline2" / "src" / "run_parser_corrected_trait_lock.py", "parser-corrected trait lock runner"),
        Artifact("experiment9q_run", "code", PROJECT / "Pipeline2" / "src" / "experiment9Q_relative_quant_anchor" / "scripts" / "run_experiment9Q.py", "Experiment9Q main runner"),
        Artifact("experiment9q_q1_lock", "code", PROJECT / "Pipeline2" / "src" / "experiment9Q_relative_quant_anchor" / "scripts" / "16_q1_v1_publication_and_q1_v2_scaffold.py", "Q1-v1 publication/lock script"),
        Artifact("dreams_paper_integration_freeze", "code", PROJECT / "tools" / "build_training_source_inventory" / "assemble_dreams_paper_integration_freeze_v1.py", "DreaMS paper integration freeze assembler"),
        Artifact("manuscript_repro_freeze", "code", PROJECT / "tools" / "build_training_source_inventory" / "assemble_manuscript_reproducibility_freeze_v1.py", "manuscript reproducibility freeze assembler"),
    ]


def table_from_artifacts(items: Iterable[Artifact]) -> pd.DataFrame:
    rows = []
    for item in items:
        exists = item.path.exists()
        size = item.path.stat().st_size if exists and item.path.is_file() else ""
        rows.append(
            {
                "artifact_id": item.artifact_id,
                "layer": item.layer,
                "path": str(item.path),
                "exists": exists,
                "bytes": size,
                "sha256": maybe_hash(item.path) if exists and item.path.is_file() else "",
                "role": item.role,
                "public_or_restricted": item.public_or_restricted,
                "notes": item.notes,
            }
        )
    return pd.DataFrame(rows)


def write_markdown_claim_matrix(claims: pd.DataFrame) -> str:
    lines = ["# Manuscript Claim-Evidence Matrix", ""]
    for _, row in claims.iterrows():
        lines.extend(
            [
                f"## {row['claim_id']}: {row['evidence_strength']}",
                "",
                f"**Claim:** {row['claim_text']}",
                "",
                f"**Primary result:** {row['primary_result']}",
                "",
                f"**Allowed wording:** {row['allowed_wording']}",
                "",
                f"**Forbidden wording:** {row['forbidden_wording']}",
                "",
                f"**Primary artifact:** `{row['primary_artifact']}`",
                "",
                f"**Remaining risk:** {row['remaining_risk']}",
                "",
            ]
        )
    return "\n".join(lines)


def simple_markdown_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = [
        "| " + " | ".join(cols) + " |",
        "| " + " | ".join(["---"] * len(cols)) + " |",
    ]
    for _, row in df.iterrows():
        vals = [str(row[col]).replace("\n", " ") for col in cols]
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def statistics_closure_text() -> str:
    return """# Manuscript Statistical Closure v1

## Primary Statistical Position

The primary Q1 inference uses sample/deployment-level bootstrap and fixed sensitivity analyses rather than a mixed model as the main claim engine.

## Primary Endpoint

`target_blank_subtracted_abundance_weighted_mean_DB`

Observed LMG1810-minus-AE1409 delta: +0.7215.

95% CI: +0.2110 to +1.3374.

## Secondary Endpoint

`target_blank_subtracted_abundance_weighted_unsaturation_index`

Observed LMG1810-minus-AE1409 delta: +0.0155.

95% CI: +0.0033 to +0.0299.

## Divergent Secondary Metric

`target_blank_subtracted_abundance_weighted_PUFA_chain_like_fraction`

Observed LMG1810-minus-AE1409 delta: -0.2660.

95% CI: -0.3951 to -0.1323.

This remains a divergent secondary metric and must not be written as confirmed PUFA abundance.

## Sensitivity Position

The Q1 mean-DB signal is PE-driver dominated. Removing all seven PE high-driver targets reduces the mean-DB delta and makes its CI cross zero. This supports a PE-driver-dominated interpretation rather than a class-universal claim.

## Mixed Model Boundary

Mixed-model-ready and fixed-effect sensitivity tables exist, but mixed-model inference is not used as the primary manuscript claim. The primary manuscript inference should be described as bootstrap- and sensitivity-based, blank-aware, and restricted to the Q1 high-constraint target set.
"""


def parameter_manifest_text() -> str:
    return """# Parameter Manifest v1

pipeline1_latest_query:
  ml_ready_query_count: 830423
  final_with_ids_mgf: E:\\Claude\\A4\\MTBLS2838\\AI-Usable\\Pipeline2\\output\\MTBLS2838\\full_library_comparison_newfilter_20260603\\pipeline1_latest_full_final_with_ids.mgf

retrieval:
  tolerance_da: 0.1
  cosine_threshold: 0.7
  strong_cosine_threshold: 0.9
  top_k: 20
  active_general_library: active_general_retrieval_library_v1_0
  lipid_trait_branch: lipid_specific_trait_branch_v0_8

experiment9q_q1:
  comparison: LMG1810_minus_AE1409
  primary_endpoint: target_blank_subtracted_abundance_weighted_mean_DB
  secondary_endpoint: target_blank_subtracted_abundance_weighted_unsaturation_index
  divergent_secondary_metric: target_blank_subtracted_abundance_weighted_PUFA_chain_like_fraction
  q1_status: blank_aware_relative_abundance_anchor
  not_absolute_quantification: true

dreams:
  manuscript_role: paper_class_candidate_trait_consistency_layer
  release_model: false
  locked_test_opened: false
  fixed_pe_q1_application_model: NegValV2
"""


def copy_selected_outputs(output_dir: Path) -> None:
    selected_dir = output_dir / "selected_reports_and_figures"
    for src in [
        NEWFILTER / "FULL_PIPELINE1_LIBRARY_RETRIEVAL_COMPARISON_20260603.md",
        ACTIVE_GENERAL / "ACTIVE_GENERAL_V1_RERUN_SUMMARY_20260603.md",
        Q1_LOCK / "EXPERIMENT9Q_Q1_V1_LOCK_REPORT_20260604.md",
        Q1_LOCK / "q1_final_claim_boundary.md",
        Q1_LOCK / "experiment9Q_risk_closure_figure_v2.pdf",
        DREAMS_FREEZE / "DREAMS_PAPER_INTEGRATION_FREEZE_V1_REPORT.md",
        DREAMS_FREEZE / "PE_negative_Q1_layer_decomposition_figure_final_v1.pdf",
        DREAMS_FREEZE / "DREAMS_MANUSCRIPT_SECTION_DRAFT_V1.md",
    ]:
        if src.exists():
            copy_if_exists(src, selected_dir)


def assemble(output_dir: Path, knowledge_dir: Path | None) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    claims = pd.DataFrame(claim_rows())
    claims.to_csv(output_dir / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv", sep="\t", index=False)
    write_text(output_dir / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.md", write_markdown_claim_matrix(claims))

    figures = pd.DataFrame(figure_rows())
    figures.to_csv(output_dir / "MANUSCRIPT_FIGURE_PLAN.tsv", sep="\t", index=False)
    write_text(
        output_dir / "MANUSCRIPT_FIGURE_PLAN.md",
        "# Manuscript Figure Plan v1\n\n" + simple_markdown_table(figures),
    )

    data_manifest = table_from_artifacts(artifact_rows())
    data_manifest.to_csv(output_dir / "data_manifest.tsv", sep="\t", index=False)

    code_manifest = table_from_artifacts(code_artifacts())
    code_manifest.to_csv(output_dir / "code_manifest.tsv", sep="\t", index=False)

    write_text(output_dir / "parameter_manifest.yaml", parameter_manifest_text())
    write_text(output_dir / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md", statistics_closure_text())

    # Directly copy model-scope/source-license tables into the freeze root.
    for src in [
        DREAMS_FREEZE / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv",
        DREAMS_FREEZE / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv",
        DREAMS_FREEZE / "paper_class_conditional_faces_license_resolution_tracker.tsv",
    ]:
        if src.exists():
            copy_if_exists(src, output_dir)

    figure_manifest = pd.DataFrame(
        [
            {
                "figure_id": "Figure_4_candidate",
                "path": str(Q1_LOCK / "experiment9Q_risk_closure_figure_v2.pdf"),
                "exists": (Q1_LOCK / "experiment9Q_risk_closure_figure_v2.pdf").exists(),
                "role": "Experiment9Q Q1 risk closure",
            },
            {
                "figure_id": "Figure_6_candidate",
                "path": str(DREAMS_FREEZE / "PE_negative_Q1_layer_decomposition_figure_final_v1.pdf"),
                "exists": (DREAMS_FREEZE / "PE_negative_Q1_layer_decomposition_figure_final_v1.pdf").exists(),
                "role": "DreaMS PE-Q1 layer decomposition",
            },
            {
                "figure_id": "Experiment9Q_publication_v2",
                "path": str(Q1_MAIN / "experiment9Q_publication_figure_v2.pdf"),
                "exists": (Q1_MAIN / "experiment9Q_publication_figure_v2.pdf").exists(),
                "role": "Experiment9Q publication figure v2",
            },
        ]
    )
    figure_manifest.to_csv(output_dir / "figure_manifest.tsv", sep="\t", index=False)

    copy_selected_outputs(output_dir)

    source_license = pd.DataFrame(
        [
            {
                "source_or_layer": "DreaMS conditional paper-class faces",
                "license_status": "public subset available; full face permission pending",
                "path": str(DREAMS_FREEZE / "paper_class_conditional_faces_license_resolution_tracker.tsv"),
                "manuscript_use": "public-only supplement; restricted full face aggregate with caveat",
            },
            {
                "source_or_layer": "Experiment9Q Q1",
                "license_status": "MTBLS2838 derived analysis",
                "path": str(Q1_LOCK),
                "manuscript_use": "primary internal analysis outputs with candidate-trait boundary",
            },
            {
                "source_or_layer": "Active general retrieval V1.0",
                "license_status": "candidate retrieval branch; source provenance managed separately",
                "path": str(ACTIVE_GENERAL),
                "manuscript_use": "retrieval candidate benchmark with benchmark caution",
            },
        ]
    )
    source_license.to_csv(output_dir / "source_license_summary.tsv", sep="\t", index=False)

    summary = f"""# Manuscript Reproducibility Freeze v1

Generated: {datetime.now(timezone.utc).isoformat(timespec="seconds")}

## Purpose

This package freezes manuscript claims, figures, manifests, model scope cards, and claim boundaries for the MTBLS2838 lipid structural-trait manuscript.

## Execution Boundary

- No new scientific experiment was run.
- No DreaMS model was trained or released.
- No locked test was opened.
- Candidate evidence remains candidate evidence; no molecular identity is promoted to confirmed truth.

## Start Here

1. `MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv`
2. `MANUSCRIPT_STATISTICAL_CLOSURE_V1.md`
3. `MANUSCRIPT_FIGURE_PLAN.tsv`
4. `data_manifest.tsv`
5. `code_manifest.tsv`
6. `source_license_summary.tsv`

## DreaMS Final Role

DreaMS is frozen as a non-release paper-class candidate-trait consistency layer.
"""
    write_text(output_dir / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_REPORT.md", summary)

    manifest_files = [
        output_dir / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv",
        output_dir / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.md",
        output_dir / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md",
        output_dir / "MANUSCRIPT_FIGURE_PLAN.tsv",
        output_dir / "MANUSCRIPT_FIGURE_PLAN.md",
        output_dir / "data_manifest.tsv",
        output_dir / "code_manifest.tsv",
        output_dir / "parameter_manifest.yaml",
        output_dir / "figure_manifest.tsv",
        output_dir / "source_license_summary.tsv",
        output_dir / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_REPORT.md",
    ]
    for extra in [
        output_dir / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv",
        output_dir / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv",
        output_dir / "paper_class_conditional_faces_license_resolution_tracker.tsv",
    ]:
        if extra.exists():
            manifest_files.append(extra)

    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "output_dir": str(output_dir),
        "no_new_experiment_run": True,
        "dreams_model_trained": False,
        "locked_test_opened": False,
        "claim_boundary": "candidate_evidence_not_confirmed_identity",
        "outputs": [
            {
                "path": str(path),
                "sha256": sha256(path),
                "bytes": path.stat().st_size,
            }
            for path in manifest_files
            if path.exists()
        ],
    }
    write_text(output_dir / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_MANIFEST.json", json.dumps(manifest, indent=2, ensure_ascii=False))

    if knowledge_dir is not None:
        knowledge_dir.mkdir(parents=True, exist_ok=True)
        for item in output_dir.iterdir():
            if item.is_file():
                copy_if_exists(item, knowledge_dir)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--knowledge-dir", type=Path)
    args = parser.parse_args()
    assemble(args.output_dir, args.knowledge_dir)


if __name__ == "__main__":
    main()
