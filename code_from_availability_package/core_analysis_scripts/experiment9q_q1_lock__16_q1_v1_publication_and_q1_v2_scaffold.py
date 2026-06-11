from __future__ import annotations

import hashlib
import json
import shutil
import textwrap
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


OUT = Path(
    r"E:\Claude\A4\MTBLS2838\AI-Usable\Pipeline2\output\MTBLS2838"
    r"\experiment9Q_AE1409_LMG1810_blank_all"
)
LOCK = OUT / "Experiment9Q_Q1_v1_lock"
PUB = LOCK / "publication_figures_tables"
Q1V2 = OUT / "Experiment9Q_Q1_v2_controlled_expansion"


def read_table(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t")


def write_table(df: pd.DataFrame, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, sep="\t", index=False)
    return path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def as_float(value: Any, default: float = np.nan) -> float:
    try:
        return float(value)
    except Exception:
        return default


def md_table(df: pd.DataFrame) -> str:
    if df.empty:
        return ""
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        lines.append("| " + " | ".join(str(row.get(c, "")).replace("|", "/") for c in cols) + " |")
    return "\n".join(lines)


def direction_matrix() -> pd.DataFrame:
    raw = read_table(OUT / "trait_abundance_direction_matrix.tsv")
    lookup = raw.set_index("metric")
    rows = [
        {
            "trait_metric": "mean_double_bonds",
            "Q0_MSMS_only_delta": as_float(lookup.loc["weighted_double_bonds", "Q0_MSMS_only_trait_evidence"]),
            "Q1_MS1_anchor_delta": as_float(
                lookup.loc["q1_blank_subtracted_abundance_weighted_mean_DB", "Q1_Q2_MS1_peakarea_anchor"]
            ),
            "main_or_secondary": "primary",
            "interpretation": "Q0 and Q1 both point LMG1810-positive.",
        },
        {
            "trait_metric": "unsaturation_index",
            "Q0_MSMS_only_delta": as_float(
                lookup.loc["weighted_unsaturation_index", "Q0_MSMS_only_trait_evidence"]
            ),
            "Q1_MS1_anchor_delta": as_float(
                lookup.loc[
                    "q1_blank_subtracted_abundance_weighted_unsaturation_index",
                    "Q1_Q2_MS1_peakarea_anchor",
                ]
            ),
            "main_or_secondary": "primary_secondary",
            "interpretation": "Q0 and Q1 both point LMG1810-positive, but UI remains secondary.",
        },
        {
            "trait_metric": "PUFA_chain_like_fraction",
            "Q0_MSMS_only_delta": as_float(
                lookup.loc["PUFA_chain_like_candidate_fraction", "Q0_MSMS_only_trait_evidence"]
            ),
            "Q1_MS1_anchor_delta": as_float(
                lookup.loc[
                    "q1_blank_subtracted_abundance_weighted_PUFA_like_fraction",
                    "Q1_Q2_MS1_peakarea_anchor",
                ]
            ),
            "main_or_secondary": "secondary_boundary",
            "interpretation": "PUFA-chain-like fraction diverges and should be treated as secondary.",
        },
    ]
    df = pd.DataFrame(rows)
    df["Q0_direction"] = np.where(df["Q0_MSMS_only_delta"] > 0, "LMG1810_positive", "AE1409_positive")
    df["Q1_direction"] = np.where(df["Q1_MS1_anchor_delta"] > 0, "LMG1810_positive", "AE1409_positive")
    return df


def hardening_table() -> pd.DataFrame:
    sources = [
        (
            "baseline_Q1_blank_aware",
            OUT / "q1_sensitivity_driver_summary.tsv",
            "baseline_all_q1_targets",
            "abundance_weighted_mean_DB",
            "abundance_weighted_unsaturation_index",
            "abundance_weighted_PUFA_chain_like_fraction",
        ),
        (
            "feature_collapsed",
            OUT / "feature_collapsed_deployment_bootstrap_contrast.tsv",
            None,
            "feature_collapsed_blank_subtracted_abundance_weighted_mean_DB",
            "feature_collapsed_blank_subtracted_abundance_weighted_unsaturation_index",
            "feature_collapsed_blank_subtracted_abundance_weighted_PUFA_chain_like_fraction",
        ),
        (
            "target_specific_blank",
            OUT / "target_blank_subtracted_deployment_bootstrap_contrast.tsv",
            None,
            "target_blank_subtracted_abundance_weighted_mean_DB",
            "target_blank_subtracted_abundance_weighted_unsaturation_index",
            "target_blank_subtracted_abundance_weighted_PUFA_chain_like_fraction",
        ),
        (
            "Q2_class_normalization_pilot",
            OUT / "q2_class_normalized_deployment_bootstrap_contrast.tsv",
            None,
            "q2_pilot_class_normalized_abundance_weighted_mean_DB",
            "q2_pilot_class_normalized_abundance_weighted_unsaturation_index",
            "q2_pilot_class_normalized_abundance_weighted_PUFA_chain_like_fraction",
        ),
    ]
    records: list[dict[str, Any]] = []
    for scenario, path, scenario_filter, mean_metric, ui_metric, pufa_metric in sources:
        df = read_table(path)
        if scenario_filter and "sensitivity_scenario" in df.columns:
            df = df[df["sensitivity_scenario"].eq(scenario_filter)].copy()
        for metric_name, source_metric in [
            ("mean_double_bonds", mean_metric),
            ("unsaturation_index", ui_metric),
            ("PUFA_chain_like_fraction", pufa_metric),
        ]:
            hit = df[df["metric"].eq(source_metric)]
            if hit.empty:
                continue
            row = hit.iloc[0]
            records.append(
                {
                    "scenario": scenario,
                    "trait_metric": metric_name,
                    "delta_observed": as_float(row.get("delta_observed")),
                    "ci95_low": as_float(row.get("ci95_low")),
                    "ci95_high": as_float(row.get("ci95_high")),
                    "n_AE1409": row.get("n_a", row.get("n_AE1409_samples", "")),
                    "n_LMG1810": row.get("n_b", row.get("n_LMG1810_samples", "")),
                    "interpretation": (
                        "LMG1810-positive" if as_float(row.get("delta_observed")) > 0 else "AE1409-positive"
                    ),
                }
            )
    return pd.DataFrame(records)


def pe_sensitivity_table() -> pd.DataFrame:
    df = read_table(OUT / "q1_pe_skeptical_reviewer_sensitivity.tsv")
    keep = [
        "baseline_no_extra_drop",
        "drop_all_7_PE_high_drivers",
        "drop_main_4_only",
        "drop_supplement_3_only",
        "drop_highest_area_PE_only",
    ]
    out = df[df["metric"].eq("abundance_weighted_mean_DB") & df["sensitivity_scenario"].isin(keep)].copy()
    out["scenario_order"] = out["sensitivity_scenario"].map({k: i for i, k in enumerate(keep)})
    out = out.sort_values("scenario_order")
    out["interpretation"] = np.where(
        out["ci95_low"].astype(float) > 0,
        "LMG1810-positive CI excludes 0",
        "LMG1810-positive direction but CI crosses 0",
    )
    return out.drop(columns=["scenario_order"])


def pe_evidence_summary() -> pd.DataFrame:
    checklist = read_table(OUT / "PE_7_evidence_checklist.tsv")
    decoy = read_table(OUT / "PE_MH_neg_decoy_blank_peakshape_review.tsv")
    rows = [
        {"evidence_item": "human expert pass", "pass_count": int((checklist["human_expert_pass"] == "yes").sum())},
        {
            "evidence_item": "fatty-acyl / chain fragment support",
            "pass_count": int(checklist["has_fatty_acyl_anion_or_chain_fragment"].astype(bool).sum()),
        },
        {
            "evidence_item": "headgroup-related support",
            "pass_count": int(checklist["has_headgroup_related_fragment"].astype(bool).sum()),
        },
        {"evidence_item": "blank fraction = 0", "pass_count": int((decoy["blank_fraction"].astype(float) == 0).sum())},
        {
            "evidence_item": "XIC minimum-points pass",
            "pass_count": int(decoy["xic_pass_min_points"].astype(bool).sum()),
        },
    ]
    df = pd.DataFrame(rows)
    df["total"] = 7
    df["max_decoy_to_target_area_ratio"] = float(decoy["decoy_to_target_area_ratio"].max())
    df["nonzero_decoy_rows"] = int((decoy["decoy_to_target_area_ratio"].fillna(0).astype(float) > 0).sum())
    df["boundary"] = "PE candidate-trait evidence; not confirmed molecular identity"
    return df


def ae1409_non_detection_summary() -> pd.DataFrame:
    nd = read_table(OUT / "PE_high_driver_AE1409_non_detection_deep_audit.tsv")
    rows = [
        {
            "audit_item": "no AE1409 Q1 PE same-adduct near m/z/RT counterpart",
            "pass_count": int((nd["AE1409_Q1_PE_same_adduct_near_mz_rt_count"].fillna(0).astype(float) == 0).sum()),
            "total": len(nd),
        },
        {
            "audit_item": "no AE1409 Q1 any-class near m/z/RT counterpart",
            "pass_count": int((nd["AE1409_Q1_any_class_near_mz_rt_count"].fillna(0).astype(float) == 0).sum()),
            "total": len(nd),
        },
        {
            "audit_item": "no AE1409 MS2 near m/z/RT same-ionmode counterpart",
            "pass_count": int((nd["AE1409_MS2_near_mz_rt_same_ionmode_count"].fillna(0).astype(float) == 0).sum()),
            "total": len(nd),
        },
    ]
    df = pd.DataFrame(rows)
    df["boundary"] = "Q1 target/MS2 non-detection audit; not full AE1409 MS1 XIC projection"
    return df


def claim_boundary_table() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "claim": "Q1 blank-aware MS1 XIC relative-abundance anchoring",
                "status": "allowed",
                "wording": "Q1 relative abundance anchoring",
            },
            {
                "claim": "LMG1810 higher abundance-weighted mean DB / UI tendency",
                "status": "allowed_with_boundary",
                "wording": "candidate-trait evidence, PE-driver dominated",
            },
            {
                "claim": "PE-driver dominated Q1 signal",
                "status": "allowed",
                "wording": "PE-driver candidate-trait interpretation",
            },
            {
                "claim": "class-universal lipid unsaturation signal",
                "status": "not_allowed",
                "wording": "current Q1-v1 is not class-universal",
            },
            {
                "claim": "confirmed PE molecular identity or mechanism",
                "status": "not_allowed",
                "wording": "molecular identity remains unconfirmed",
            },
            {
                "claim": "Holm-style absolute quantification / pooled-QC drift correction",
                "status": "not_allowed",
                "wording": "Q1 is relative abundance anchoring only",
            },
        ]
    )


def draw_publication_figure(
    direction: pd.DataFrame,
    hard: pd.DataFrame,
    pe_sens: pd.DataFrame,
    pe_sum: pd.DataFrame,
    nd_sum: pd.DataFrame,
    boundary: pd.DataFrame,
) -> dict[str, Path]:
    fig, axes = plt.subplots(2, 3, figsize=(18, 10.5))
    fig.suptitle("Experiment9Q Q1-v1 risk closure and claim governance", fontsize=15)

    ax = axes[0, 0]
    mat = np.array(
        [
            np.sign(direction["Q0_MSMS_only_delta"].astype(float).to_numpy()),
            np.sign(direction["Q1_MS1_anchor_delta"].astype(float).to_numpy()),
        ]
    )
    im = ax.imshow(mat, cmap="RdYlGn", vmin=-1, vmax=1, aspect="auto")
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["Q0 MS/MS", "Q1 MS1 XIC"], fontsize=9)
    ax.set_xticks(range(len(direction)))
    ax.set_xticklabels(direction["trait_metric"], rotation=25, ha="right", fontsize=8)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = direction.iloc[j]["Q0_MSMS_only_delta"] if i == 0 else direction.iloc[j]["Q1_MS1_anchor_delta"]
            ax.text(j, i, f"{val:.3g}", ha="center", va="center", fontsize=8)
    ax.set_title("A. Q0 vs Q1 direction matrix")

    ax = axes[0, 1]
    hmean = hard[hard["trait_metric"].eq("mean_double_bonds")].copy()
    y = np.arange(len(hmean))
    ax.errorbar(
        hmean["delta_observed"],
        y,
        xerr=[
            hmean["delta_observed"] - hmean["ci95_low"],
            hmean["ci95_high"] - hmean["delta_observed"],
        ],
        fmt="o",
        color="#3b6d8c",
        ecolor="#9bb9c9",
    )
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(hmean["scenario"], fontsize=8)
    ax.set_xlabel("LMG1810 - AE1409 mean DB delta")
    ax.set_title("B. Hardening sensitivity")

    ax = axes[0, 2]
    ps = pe_sens.copy()
    y = np.arange(len(ps))
    ax.errorbar(
        ps["delta_observed"],
        y,
        xerr=[ps["delta_observed"] - ps["ci95_low"], ps["ci95_high"] - ps["delta_observed"]],
        fmt="o",
        color="#8c5d3b",
        ecolor="#cbb49f",
    )
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(ps["sensitivity_scenario"], fontsize=7)
    ax.set_xlabel("LMG1810 - AE1409 mean DB delta")
    ax.set_title("C. PE-driver skeptical sensitivity")

    ax = axes[1, 0]
    x = np.arange(len(pe_sum))
    ax.bar(x, pe_sum["pass_count"], color=["#5f8d4e", "#5f8d4e", "#c79f43", "#5f8d4e", "#5f8d4e"])
    ax.set_ylim(0, 7.8)
    ax.set_ylabel("pass count / 7")
    ax.set_xticks(x)
    ax.set_xticklabels(pe_sum["evidence_item"], rotation=35, ha="right", fontsize=7)
    max_decoy = float(pe_sum["max_decoy_to_target_area_ratio"].iloc[0])
    nonzero = int(pe_sum["nonzero_decoy_rows"].iloc[0])
    ax.text(0.02, 0.93, f"max decoy/target={max_decoy:.6f}\nnonzero decoy rows={nonzero}/7", transform=ax.transAxes, fontsize=8)
    ax.set_title("D. PE 7 evidence checklist")

    ax = axes[1, 1]
    ax.barh(nd_sum["audit_item"], nd_sum["pass_count"], color="#6a8c78")
    ax.set_xlim(0, 7.5)
    ax.set_xlabel("no-counterpart count / 7")
    ax.tick_params(axis="y", labelsize=7)
    for i, v in enumerate(nd_sum["pass_count"]):
        ax.text(v + 0.08, i, f"{v}/7", va="center", fontsize=8)
    ax.set_title("E. AE1409 non-detection audit")

    ax = axes[1, 2]
    ax.axis("off")
    allowed = "\n".join(
        textwrap.fill(f"+ {r.claim}", width=45, subsequent_indent="  ")
        for r in boundary.itertuples(index=False)
        if str(r.status).startswith("allowed")
    )
    not_allowed = "\n".join(
        textwrap.fill(f"- {r.claim}", width=45, subsequent_indent="  ")
        for r in boundary.itertuples(index=False)
        if r.status == "not_allowed"
    )
    text = (
        "F. Claim boundary\n\n"
        "Allowed / bounded:\n"
        f"{allowed}\n\n"
        "Not allowed:\n"
        f"{not_allowed}\n\n"
        "Q1-v1 is locked; Q1-v2 controlled expansion is separate."
    )
    ax.text(0, 1, text, va="top", fontsize=9, linespacing=1.35)

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    png = PUB / "experiment9Q_Q1_v1_governance_six_panel.png"
    pdf = PUB / "experiment9Q_Q1_v1_governance_six_panel.pdf"
    fig.savefig(png, dpi=180)
    fig.savefig(pdf)
    plt.close(fig)
    return {"six_panel_png": png, "six_panel_pdf": pdf}


def superseded_registry() -> pd.DataFrame:
    rows = [
        {
            "legacy_item": "PE_7_expert_review_sheet_filled_model_assisted.tsv",
            "superseded_by": "PE_7_expert_review_sheet_filled_expert.tsv",
            "scope": "7 PE high-driver candidate-trait dossiers",
            "reason": "User confirmed all 7 dossiers pass human expert candidate-trait review.",
        },
        {
            "legacy_item": "PE_7_expert_review_sheet_filled_model_assisted_summary.tsv",
            "superseded_by": "PE_7_expert_review_sheet_filled_expert_summary.tsv",
            "scope": "7 PE high-driver candidate-trait dossiers",
            "reason": "Human expert pass count is now 7/7; model-assisted-only status is historical.",
        },
        {
            "legacy_item": "Any statement that target-specific PE decoy signal is zero for all 7",
            "superseded_by": "PE_MH_neg_decoy_blank_peakshape_review.tsv; PE_7_evidence_checklist.tsv",
            "scope": "PE target-specific decoy XIC",
            "reason": "Decoy-XIC merge bug was fixed. Correct status: 5/7 PE rows have low nonzero decoy signal; max decoy/target area ratio 0.003838.",
        },
        {
            "legacy_item": "Experiment9Q sections stating PE human expert visual review pending",
            "superseded_by": "EXPERIMENT9Q_CURRENT_PROGRESS_SUMMARY_20260604.md Section 18; Experiment9Q_Q1_v1_lock",
            "scope": "7 PE high-driver dossiers only",
            "reason": "User confirmed all 7 PE dossiers pass. This does not complete the broader 220-row manual audit.",
        },
        {
            "legacy_item": "Q1 controlled expansion candidate pool",
            "superseded_by": "not superseded; moved to Q1-v2 preregistered expansion track",
            "scope": "Q1-v2 planning",
            "reason": "Controlled expansion remains a candidate pool and must not be mixed into Q1-v1 locked result.",
        },
    ]
    return pd.DataFrame(rows)


def write_publication_docs(outputs: dict[str, Path]) -> dict[str, Path]:
    caption = PUB / "experiment9Q_Q1_v1_figure_caption.md"
    caption_lines = [
        "# Experiment9Q Q1-v1 Governance Figure Caption",
        "",
        "Figure: Experiment9Q Q1-v1 risk closure and claim governance.",
        "",
        "Panel A compares Q0 MS/MS-only trait evidence and Q1 blank-aware MS1 XIC relative-abundance anchoring. Mean double bonds and unsaturation index point LMG1810-positive, while PUFA-chain-like fraction diverges and remains a secondary boundary metric.",
        "",
        "Panel B shows hardening sensitivity: baseline Q1, feature collapse, target-specific blank correction, and Q2 class-normalization pilot retain an LMG1810-positive mean-DB signal.",
        "",
        "Panel C shows PE-driver skeptical sensitivity. The mean-DB direction is not driven by a single PE row, but dropping all 7 reviewed PE high-driver rows makes the CI cross zero, so Q1-v1 is PE-driver dominated rather than class-universal.",
        "",
        "Panel D summarizes the 7 PE dossiers: 7/7 human expert pass for candidate-trait evidence, 7/7 fatty-acyl/chain support, 5/7 headgroup support, 7/7 blank fraction zero, and low but nonzero target-specific decoy signal in 5/7 rows with max decoy/target area ratio 0.003838.",
        "",
        "Panel E shows the AE1409 non-detection audit in the current Q1/MS2 layer: 7/7 PE high-driver targets have no AE1409 Q1 PE same-adduct near m/z/RT counterpart and no AE1409 MS2 near m/z/RT same-ionmode counterpart.",
        "",
        "Panel F states the claim boundary: Q1-v1 supports PE-driver candidate-trait evidence and blank-aware relative abundance anchoring; it does not confirm PE molecular identity, PE mechanism, pooled-QC drift correction, or absolute quantification.",
    ]
    caption.write_text("\n".join(caption_lines), encoding="utf-8")

    registry = superseded_registry()
    registry_path = write_table(registry, PUB / "q1_v1_superseded_legacy_registry.tsv")
    statement = PUB / "Q1_V1_SUPERSEDED_LEGACY_STATEMENT.md"
    statement.write_text(
        "\n".join(
            [
                "# Q1-v1 Superseded Legacy Statement",
                "",
                "The Experiment9Q Q1-v1 lock supersedes older PE-specific model-assisted-only and decoy-all-zero interpretations.",
                "",
                "Current corrected PE decoy interpretation: target-specific PE decoy XIC is low but nonzero in 5/7 reviewed PE rows, with maximum decoy/target area ratio 0.003838.",
                "",
                "Current PE review interpretation: the 7 PE high-driver dossiers have user-confirmed human expert pass status for candidate-trait evidence. This does not confirm molecular identity or mechanism.",
                "",
                "The broader non-PE manual/provenance audit remains separate and should not be marked complete by the PE Q1-v1 lock.",
                "",
                md_table(registry),
            ]
        ),
        encoding="utf-8",
    )
    outputs.update({"figure_caption": caption, "superseded_registry": registry_path, "superseded_statement": statement})
    return outputs


def create_q1v2_scaffold() -> dict[str, Path]:
    Q1V2.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}

    protocol_src = OUT / "q1_controlled_expansion_preregistered_protocol.yaml"
    protocol_dest = Q1V2 / "Q1_V2_PREREGISTERED_PROTOCOL.yaml"
    if protocol_src.exists():
        shutil.copy2(protocol_src, protocol_dest)
        outputs["q1_v2_protocol_yaml"] = protocol_dest

    summary_src = OUT / "q1_controlled_expansion_candidate_pool_summary.tsv"
    if summary_src.exists():
        summary_dest = Q1V2 / "q1_v2_controlled_expansion_candidate_pool_summary.tsv"
        shutil.copy2(summary_src, summary_dest)
        outputs["q1_v2_candidate_pool_summary"] = summary_dest

    checklist = pd.DataFrame(
        [
            {"step_order": 1, "step": "freeze candidate inclusion rules", "status": "completed_from_preregistered_protocol", "q1_v1_mixing_allowed": "no"},
            {"step_order": 2, "step": "XIC extraction", "status": "pending_Q1_v2", "q1_v1_mixing_allowed": "no"},
            {"step_order": 3, "step": "feature collapse", "status": "pending_Q1_v2", "q1_v1_mixing_allowed": "no"},
            {"step_order": 4, "step": "target-specific blank correction", "status": "pending_Q1_v2", "q1_v1_mixing_allowed": "no"},
            {"step_order": 5, "step": "true mass-shift decoy XIC", "status": "pending_Q1_v2", "q1_v1_mixing_allowed": "no"},
            {"step_order": 6, "step": "area-weighted decoy policy", "status": "pending_Q1_v2", "q1_v1_mixing_allowed": "no"},
            {"step_order": 7, "step": "PE-excluded and class-excluded sensitivity", "status": "pending_Q1_v2", "q1_v1_mixing_allowed": "no"},
            {"step_order": 8, "step": "author-reference layer comparison", "status": "pending_Q1_v2", "q1_v1_mixing_allowed": "no"},
            {"step_order": 9, "step": "final Q1-v2 claim boundary", "status": "pending_Q1_v2", "q1_v1_mixing_allowed": "no"},
        ]
    )
    outputs["q1_v2_execution_checklist"] = write_table(checklist, Q1V2 / "q1_v2_execution_checklist.tsv")

    matrix = pd.DataFrame(
        [
            {"observed_result": "still PE-dominated", "interpretation": "PE is a stable main driver; Q1-v1 is extended but remains PE-driver dominated."},
            {"observed_result": "multiple classes support signal", "interpretation": "Upgrade to broader class-supported abundance-anchored DB signal."},
            {"observed_result": "direction weakens", "interpretation": "Q1-v1 remains a narrow high-confidence candidate-trait anchor with method value."},
            {"observed_result": "DGTS_DGTA or PC remain opposite", "interpretation": "Evidence-layer discrepancy is reinforced, not automatically an error."},
        ]
    )
    outputs["q1_v2_interpretation_matrix"] = write_table(matrix, Q1V2 / "q1_v2_success_interpretation_matrix.tsv")

    boundary = Q1V2 / "Q1_V2_CLAIM_BOUNDARY.md"
    boundary.write_text(
        "\n".join(
            [
                "# Experiment9Q Q1-v2 Controlled Expansion Claim Boundary",
                "",
                "Q1-v2 is a separate controlled-expansion track. It must not modify or reinterpret the locked Q1-v1 result module.",
                "",
                "Q1-v2 may become a new result only after XIC extraction, feature collapse, target-specific blank correction, true mass-shift decoy XIC, area-weighted decoy policy, class-excluded sensitivity, and a final claim boundary are completed.",
                "",
                "The controlled expansion candidate pool is not a current Q1 quantitative result.",
                "",
                "Success is not defined as stronger significance. Success is an auditable answer to whether the expanded signal remains PE-driver dominated, becomes broader class-supported, weakens, or exposes stable evidence-layer discrepancies.",
            ]
        ),
        encoding="utf-8",
    )
    outputs["q1_v2_claim_boundary"] = boundary

    plan = Q1V2 / "Q1_V2_CONTROLLED_EXPANSION_PLAN.md"
    plan.write_text(
        "\n".join(
            [
                "# Experiment9Q Q1-v2 Controlled Expansion Plan",
                "",
                "## Status",
                "",
                "Preregistered planning package only. No controlled-expansion XIC extraction was run by this packaging step.",
                "",
                "## Core Question",
                "",
                "After preregistered controlled expansion, does the Q1 DB / unsaturation signal remain PE-driver dominated, become supported by multiple lipid classes, weaken, or preserve DGTS_DGTA / PC discrepancy as evidence-layer separation?",
                "",
                "## Required Steps",
                "",
                md_table(checklist),
                "",
                "## Interpretation Matrix",
                "",
                md_table(matrix),
            ]
        ),
        encoding="utf-8",
    )
    outputs["q1_v2_plan_md"] = plan
    return outputs


def write_manifest(outputs: dict[str, Path], path: Path, extra: dict[str, Any] | None = None) -> Path:
    records = []
    for key, out_path in outputs.items():
        if out_path.exists() and out_path.is_file():
            records.append(
                {
                    "key": key,
                    "path": str(out_path),
                    "bytes": out_path.stat().st_size,
                    "sha256": sha256_file(out_path),
                }
            )
    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "script": str(Path(__file__).resolve()),
        "records": records,
    }
    if extra:
        manifest.update(extra)
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def main() -> None:
    PUB.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}

    direction = direction_matrix()
    hard = hardening_table()
    pe_sens = pe_sensitivity_table()
    pe_sum = pe_evidence_summary()
    nd_sum = ae1409_non_detection_summary()
    boundary = claim_boundary_table()

    outputs["direction_matrix"] = write_table(direction, PUB / "q1_v1_q0_q1_direction_matrix.tsv")
    outputs["hardening_sensitivity"] = write_table(hard, PUB / "q1_v1_hardening_sensitivity_for_figure.tsv")
    outputs["pe_driver_sensitivity"] = write_table(pe_sens, PUB / "q1_v1_pe_driver_sensitivity_for_figure.tsv")
    outputs["pe_evidence_summary"] = write_table(pe_sum, PUB / "q1_v1_pe_evidence_checklist_summary.tsv")
    outputs["ae1409_non_detection_summary"] = write_table(nd_sum, PUB / "q1_v1_ae1409_non_detection_summary.tsv")
    outputs["claim_boundary_table"] = write_table(boundary, PUB / "q1_v1_claim_boundary_table.tsv")
    outputs.update(draw_publication_figure(direction, hard, pe_sens, pe_sum, nd_sum, boundary))
    outputs = write_publication_docs(outputs)
    outputs["q1_v1_publication_manifest"] = write_manifest(
        outputs,
        PUB / "q1_v1_publication_figures_tables_manifest.json",
        {
            "track": "A_Q1_v1_locked_publication_tables_and_figures",
            "boundary": "No new Q1-v1 experiment. Only figure/table/caption/superseded registry generation.",
        },
    )

    q1v2_outputs = create_q1v2_scaffold()
    q1v2_outputs["q1_v2_manifest"] = write_manifest(
        q1v2_outputs,
        Q1V2 / "q1_v2_scaffold_manifest.json",
        {
            "track": "B_Q1_v2_controlled_expansion_scaffold",
            "boundary": "Planning package only; no XIC extraction or Q1-v2 quantitative result generated.",
        },
    )

    all_outputs = {**outputs, **q1v2_outputs}
    root_manifest = write_manifest(
        all_outputs,
        OUT / "experiment9Q_two_track_publication_manifest.json",
        {
            "tracks": {
                "A": "Q1-v1 locked result module: figures, tables, captions, superseded registry only.",
                "B": "Q1-v2 controlled expansion scaffold: preregistered planning package only.",
            }
        },
    )
    print(json.dumps({"manifest": str(root_manifest), "outputs": {k: str(v) for k, v in all_outputs.items()}}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
