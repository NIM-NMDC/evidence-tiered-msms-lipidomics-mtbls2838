#!/usr/bin/env python
"""Build manuscript v0 writing and figure artifacts from frozen evidence.

This is a manuscript assembly script only. It reads frozen Q1, DreaMS and
claim-governance outputs, then writes draft text, figure drafts and manifests.
It does not run new scientific experiments, train models, or open locked tests.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


ROOT = Path(r"E:\Claude")
PROJECT = ROOT / "A4" / "MTBLS2838" / "AI-Usable"
Q1 = PROJECT / "Pipeline2" / "output" / "MTBLS2838" / "experiment9Q_AE1409_LMG1810_blank_all"
Q1_LOCK = Q1 / "Experiment9Q_Q1_v1_lock"
ASSEMBLY_V2 = ROOT / "generated_libraries" / "MANUSCRIPT_ASSEMBLY_V2_20260610"
DREAMS = (
    ROOT
    / "generated_libraries"
    / "paper_class_scope_hardening_v1_20260609"
    / "DREAMS_PAPER_INTEGRATION_FREEZE_V1"
)
FREEZE = ROOT / "generated_libraries" / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_20260610"


def read_tsv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path: Path, rows: list[dict[str, str]], fieldnames: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def to_float(value: str | None) -> float | None:
    if value is None or value == "":
        return None
    try:
        parsed = float(value)
    except ValueError:
        return None
    if math.isnan(parsed) or math.isinf(parsed):
        return None
    return parsed


def row_by(rows: list[dict[str, str]], key: str, value: str) -> dict[str, str] | None:
    for row in rows:
        if row.get(key) == value:
            return row
    return None


def boolish(value: str | None) -> bool:
    return str(value).strip().lower() in {"true", "yes", "1", "pass", "passed"}


@dataclass
class IntervalPoint:
    label: str
    delta: float
    low: float | None
    high: float | None
    note: str


def savefig(fig: plt.Figure, out_base: Path) -> None:
    out_base.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_base.with_suffix(".png"), dpi=260, bbox_inches="tight")
    fig.savefig(out_base.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def draw_figure1(out_dir: Path) -> list[Path]:
    fig, ax = plt.subplots(figsize=(13.5, 6.8))
    ax.set_axis_off()
    fig.patch.set_facecolor("white")

    boxes = [
        ("830,423 latest-LSH\nMS/MS spectra", "AI-usable query layer\nwith provenance", 0.04, 0.58, "#e8f1fb"),
        ("Strict retrieval", "candidate molecular\nretrieval difficulty", 0.22, 0.58, "#f3f0ff"),
        ("Lipid trait branch", "candidate class/DB\nstructural traits", 0.40, 0.58, "#edf7ee"),
        ("Q1 MS1 anchoring", "blank-aware relative\nXIC abundance", 0.58, 0.58, "#fff4de"),
        ("PE-driver closure", "risk closure and\nsensitivity", 0.76, 0.58, "#fce8e6"),
        ("DreaMS layer", "non-release trait\nconsistency only", 0.40, 0.24, "#e8f4f2"),
        ("Claim governance", "forbidden claims,\nout-of-scope faces", 0.76, 0.24, "#f2f2f2"),
    ]
    width = 0.15
    height = 0.20
    for title, subtitle, x, y, color in boxes:
        patch = FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            linewidth=1.2,
            edgecolor="#333333",
            facecolor=color,
        )
        ax.add_patch(patch)
        ax.text(x + width / 2, y + height * 0.63, title, ha="center", va="center", fontsize=12, fontweight="bold")
        ax.text(x + width / 2, y + height * 0.30, subtitle, ha="center", va="center", fontsize=9.5)

    def arrow(x1: float, y1: float, x2: float, y2: float, rad: float = 0.0) -> None:
        ax.add_patch(
            FancyArrowPatch(
                (x1, y1),
                (x2, y2),
                arrowstyle="-|>",
                mutation_scale=14,
                linewidth=1.2,
                color="#444444",
                connectionstyle=f"arc3,rad={rad}",
            )
        )

    for i in range(4):
        x1 = boxes[i][2] + width
        y1 = boxes[i][3] + height / 2
        x2 = boxes[i + 1][2]
        y2 = boxes[i + 1][3] + height / 2
        arrow(x1, y1, x2, y2)
    arrow(0.475, 0.58, 0.475, 0.44)
    arrow(0.835, 0.58, 0.835, 0.44)
    arrow(0.55, 0.34, 0.76, 0.34)

    ax.text(0.50, 0.92, "Evidence-tiered MS/MS lipid structural-trait workflow", ha="center", fontsize=17, fontweight="bold")
    ax.text(
        0.50,
        0.08,
        "Identity != trait != abundance != AI consistency. Candidate evidence remains candidate evidence unless curated.",
        ha="center",
        fontsize=12,
        fontweight="bold",
        color="#222222",
    )
    ax.text(
        0.50,
        0.015,
        "Figure 1 draft from frozen manuscript assembly; no new experiment, model training or locked-test use.",
        ha="center",
        fontsize=8.5,
        color="#666666",
    )
    out_base = out_dir / "figures" / "Figure_1_evidence_tiered_workflow_v0"
    savefig(fig, out_base)
    return [out_base.with_suffix(".png"), out_base.with_suffix(".pdf")]


def draw_figure4(out_dir: Path) -> tuple[list[Path], dict[str, str]]:
    target = read_tsv(Q1 / "target_blank_subtracted_deployment_bootstrap_contrast.tsv")
    feature = read_tsv(Q1 / "feature_collapsed_deployment_bootstrap_contrast.tsv")
    group_target = read_tsv(Q1 / "group_blank_vs_target_blank_contrast.tsv")
    q2 = read_tsv(Q1 / "q2_vs_q1_trait_signal_delta.tsv")
    direction = read_tsv(Q1 / "trait_abundance_direction_matrix.tsv")
    skeptical = read_tsv(Q1 / "q1_pe_skeptical_reviewer_sensitivity.tsv")

    primary_metrics = [
        ("Mean DB", "target_blank_subtracted_abundance_weighted_mean_DB"),
        ("Unsaturation index", "target_blank_subtracted_abundance_weighted_unsaturation_index"),
        ("PUFA-chain-like", "target_blank_subtracted_abundance_weighted_PUFA_chain_like_fraction"),
    ]
    primary_points: list[IntervalPoint] = []
    for label, metric in primary_metrics:
        row = row_by(target, "metric", metric)
        if row:
            primary_points.append(
                IntervalPoint(
                    label=label,
                    delta=to_float(row.get("delta_observed")) or 0.0,
                    low=to_float(row.get("ci95_low")),
                    high=to_float(row.get("ci95_high")),
                    note=f"n={row.get('n_a')}/{row.get('n_b')}",
                )
            )

    sens_points: list[IntervalPoint] = []
    baseline = row_by(skeptical, "sensitivity_scenario", "baseline_no_extra_drop")
    if baseline:
        sens_points.append(
            IntervalPoint(
                "Q1 baseline",
                to_float(baseline.get("delta_observed")) or 0.0,
                to_float(baseline.get("ci95_low")),
                to_float(baseline.get("ci95_high")),
                "group blank",
            )
        )
    row = row_by(target, "metric", "target_blank_subtracted_abundance_weighted_mean_DB")
    if row:
        sens_points.append(
            IntervalPoint(
                "Target blank",
                to_float(row.get("delta_observed")) or 0.0,
                to_float(row.get("ci95_low")),
                to_float(row.get("ci95_high")),
                "target-specific blank",
            )
        )
    row = row_by(feature, "metric", "feature_collapsed_blank_subtracted_abundance_weighted_mean_DB")
    if row:
        sens_points.append(
            IntervalPoint(
                "Feature collapse",
                to_float(row.get("delta_observed")) or 0.0,
                to_float(row.get("ci95_low")),
                to_float(row.get("ci95_high")),
                "feature-level collapse",
            )
        )
    row = row_by(q2, "q2_metric", "q2_pilot_class_normalized_abundance_weighted_mean_DB")
    if row:
        sens_points.append(
            IntervalPoint(
                "Q2 pilot",
                to_float(row.get("q2_delta")) or 0.0,
                to_float(row.get("q2_ci95_low")),
                to_float(row.get("q2_ci95_high")),
                "class-normalized sensitivity",
            )
        )
    row = row_by(group_target, "target_blank_metric", "target_blank_subtracted_abundance_weighted_mean_DB")
    if row:
        val = to_float(row.get("q1_group_blank_delta"))
        if val is not None:
            sens_points.append(IntervalPoint("Group blank", val, None, None, "original Q1 correction"))

    pe_rows = [r for r in skeptical if r.get("metric") == "abundance_weighted_mean_DB"]
    pe_keep = [
        "baseline_no_extra_drop",
        "drop_all_7_PE_high_drivers",
        "drop_main_4_only",
        "drop_supplement_3_only",
        "drop_highest_area_PE_only",
    ]
    pe_points: list[IntervalPoint] = []
    for scenario in pe_keep:
        row = row_by(pe_rows, "sensitivity_scenario", scenario)
        if row:
            pe_points.append(
                IntervalPoint(
                    scenario.replace("_", " ").replace("drop all 7 PE high drivers", "drop all PE7"),
                    to_float(row.get("delta_observed")) or 0.0,
                    to_float(row.get("ci95_low")),
                    to_float(row.get("ci95_high")),
                    f"drop={row.get('dropped_target_count')}",
                )
            )

    # Direction matrix uses sign only to avoid mixing incomparable scales.
    direction_rows = [
        ("Q0 weighted DB", "weighted_double_bonds", "Q0_MSMS_only_trait_evidence"),
        ("Q0 PUFA-like", "PUFA_like_fraction", "Q0_MSMS_only_trait_evidence"),
        ("Q1 mean DB", "q1_blank_subtracted_abundance_weighted_mean_DB", "Q1_Q2_MS1_peakarea_anchor"),
        ("Q1 UI", "q1_blank_subtracted_abundance_weighted_unsaturation_index", "Q1_Q2_MS1_peakarea_anchor"),
        ("Q1 PUFA-like", "q1_blank_subtracted_abundance_weighted_PUFA_like_fraction", "Q1_Q2_MS1_peakarea_anchor"),
    ]
    matrix_values: list[float] = []
    matrix_labels: list[str] = []
    matrix_notes: list[str] = []
    for label, metric, col in direction_rows:
        row = row_by(direction, "metric", metric)
        val = to_float(row.get(col)) if row else None
        if val is not None:
            matrix_values.append(1.0 if val > 0 else -1.0 if val < 0 else 0.0)
            matrix_labels.append(label)
            matrix_notes.append(f"{val:+.3g}")

    fig = plt.figure(figsize=(13.5, 10.5), constrained_layout=True)
    grid = fig.add_gridspec(2, 2)
    ax_a = fig.add_subplot(grid[0, 0])
    ax_b = fig.add_subplot(grid[0, 1])
    ax_c = fig.add_subplot(grid[1, 0])
    ax_d = fig.add_subplot(grid[1, 1])

    if matrix_values:
        ax_a.imshow([[v] for v in matrix_values], cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
        ax_a.set_yticks(range(len(matrix_labels)), matrix_labels)
        ax_a.set_xticks([0], ["Direction"])
        for i, note in enumerate(matrix_notes):
            ax_a.text(0, i, note, ha="center", va="center", fontsize=10, fontweight="bold", color="white")
    ax_a.set_title("A. Q0/Q1 direction matrix", loc="left", fontweight="bold")
    ax_a.text(0.0, len(matrix_values) + 0.15, "Red = LMG1810 higher; blue = AE1409 higher", fontsize=8, transform=ax_a.transData)

    def interval_plot(ax: plt.Axes, points: list[IntervalPoint], title: str, color: str = "#2468a2") -> None:
        y = list(range(len(points)))
        vals = [p.delta for p in points]
        lows = [p.low if p.low is not None else p.delta for p in points]
        highs = [p.high if p.high is not None else p.delta for p in points]
        span = max(highs) - min(lows) if points else 1.0
        span = span if span > 0 else 1.0
        ax.axvline(0, color="#666666", lw=1, linestyle="--")
        for yi, p in zip(y, points):
            if p.low is not None and p.high is not None:
                ax.plot([p.low, p.high], [yi, yi], color=color, lw=2.2)
            ax.scatter([p.delta], [yi], color=color, s=48, zorder=3)
            label_x = p.delta + (0.025 * span if p.delta >= 0 else -0.025 * span)
            ax.text(label_x, yi, f"{p.delta:+.3g}", fontsize=8, ha="left" if p.delta >= 0 else "right", va="center")
        ax.set_yticks(y, [p.label for p in points])
        ax.invert_yaxis()
        ax.set_xlabel("LMG1810 - AE1409 delta")
        ax.set_title(title, loc="left", fontweight="bold")
        ax.set_xlim(min(lows) - 0.12 * span, max(highs) + 0.18 * span)
        ax.grid(axis="x", color="#dddddd", linewidth=0.7)

    interval_plot(ax_b, primary_points, "B. Primary Q1 endpoints", "#2468a2")
    interval_plot(ax_c, sens_points, "C. Mean-DB hardening sensitivity", "#1f7a3a")
    interval_plot(ax_d, pe_points, "D. PE-driver sensitivity", "#9f3a2f")

    fig.suptitle("Figure 4 draft. Q1 abundance anchoring supports a PE-driven unsaturation signal", fontsize=15, fontweight="bold")
    out_base = out_dir / "figures" / "Figure_4_Q1_abundance_anchoring_v0"
    savefig(fig, out_base)
    summary = {
        "mean_db_delta": f"{primary_points[0].delta:+.4f}" if primary_points else "",
        "mean_db_ci": f"{primary_points[0].low:+.4f} to {primary_points[0].high:+.4f}" if primary_points and primary_points[0].low is not None else "",
        "ui_delta": f"{primary_points[1].delta:+.4f}" if len(primary_points) > 1 else "",
        "pufa_like_delta": f"{primary_points[2].delta:+.4f}" if len(primary_points) > 2 else "",
    }
    return [out_base.with_suffix(".png"), out_base.with_suffix(".pdf")], summary


def draw_figure5(out_dir: Path) -> tuple[list[Path], dict[str, str]]:
    checklist = read_tsv(Q1 / "PE_7_evidence_checklist.tsv")
    frag = read_tsv(Q1 / "PE_MH_neg_fragment_plausibility_audit.tsv")
    risk = read_tsv(Q1 / "PE_MH_neg_decoy_blank_peakshape_review.tsv")
    nondetect = read_tsv(Q1 / "PE_high_driver_AE1409_non_detection_deep_audit.tsv")
    presence = read_tsv(Q1 / "PE_high_driver_presence_enrichment_summary.tsv")
    skeptical = read_tsv(Q1 / "q1_pe_skeptical_reviewer_sensitivity.tsv")

    n = len(checklist)
    fatty = sum(1 for row in checklist if boolish(row.get("has_fatty_acyl_anion_or_chain_fragment")))
    head = sum(1 for row in checklist if boolish(row.get("has_headgroup_related_fragment")))
    human = sum(1 for row in checklist if boolish(row.get("human_expert_pass")))
    decoy_low = sum(1 for row in checklist if (to_float(row.get("decoy_to_target_area_ratio")) or 0.0) <= 0.005)
    max_decoy = max([to_float(row.get("decoy_to_target_area_ratio")) or 0.0 for row in checklist], default=0.0)
    blank_zero = sum(1 for row in risk if (to_float(row.get("blank_fraction")) or 0.0) == 0.0)
    xic_pass = sum(1 for row in risk if boolish(row.get("xic_pass_min_points")))
    no_ae = sum(1 for row in nondetect if str(row.get("AE1409_near_mz_rt_targets", "0")).strip() in {"0", ""})

    evidence_counts = [
        ("Human pass", human),
        ("Fatty-acyl support", fatty),
        ("Headgroup support", head),
        ("Blank fraction 0", blank_zero),
        ("XIC min-points pass", xic_pass),
        ("Low decoy/target", decoy_low),
        ("No AE1409 near feature", no_ae),
    ]

    area_rows = sorted(
        checklist,
        key=lambda r: to_float(r.get("peak_area_blank_subtracted")) or 0.0,
        reverse=False,
    )
    target_labels = [r.get("target_id", "").replace("Q9Q_", "") for r in area_rows]
    areas = [(to_float(r.get("peak_area_blank_subtracted")) or 0.0) / 1000.0 for r in area_rows]
    decoys = [to_float(r.get("decoy_to_target_area_ratio")) or 0.0 for r in area_rows]

    pe_rows = [r for r in skeptical if r.get("metric") == "abundance_weighted_mean_DB"]
    pe_scenarios = ["baseline_no_extra_drop", "drop_all_7_PE_high_drivers", "drop_main_4_only", "drop_supplement_3_only"]
    pe_points: list[IntervalPoint] = []
    for scenario in pe_scenarios:
        row = row_by(pe_rows, "sensitivity_scenario", scenario)
        if row:
            pe_points.append(
                IntervalPoint(
                    scenario.replace("_", " ").replace("baseline no extra drop", "baseline").replace("drop all 7 PE high drivers", "drop all PE7"),
                    to_float(row.get("delta_observed")) or 0.0,
                    to_float(row.get("ci95_low")),
                    to_float(row.get("ci95_high")),
                    "",
                )
            )

    fig = plt.figure(figsize=(13.5, 10.5), constrained_layout=True)
    grid = fig.add_gridspec(2, 2)
    ax_a = fig.add_subplot(grid[0, 0])
    ax_b = fig.add_subplot(grid[0, 1])
    ax_c = fig.add_subplot(grid[1, 0])
    ax_d = fig.add_subplot(grid[1, 1])

    labels = [x[0] for x in evidence_counts]
    counts = [x[1] for x in evidence_counts]
    ax_a.barh(range(len(labels)), counts, color="#4a7c59")
    ax_a.set_yticks(range(len(labels)), labels)
    ax_a.invert_yaxis()
    ax_a.set_xlim(0, max(7, n))
    ax_a.set_xlabel(f"Count out of {n}")
    for i, c in enumerate(counts):
        ax_a.text(c + 0.08, i, f"{c}/{n}", va="center", fontsize=9)
    ax_a.set_title("A. PE7 evidence checklist", loc="left", fontweight="bold")

    ax_b.barh(range(len(target_labels)), areas, color="#9f3a2f")
    ax_b.set_yticks(range(len(target_labels)), target_labels)
    ax_b.set_xlabel("Blank-subtracted area (x1000)")
    ax_b.set_title("B. PE high-driver area contribution", loc="left", fontweight="bold")
    ax_b.grid(axis="x", color="#dddddd", linewidth=0.7)

    ax_c.scatter(areas, decoys, s=60, color="#2468a2")
    for x, y, label in zip(areas, decoys, target_labels):
        ax_c.text(x, y + 0.00012, label, fontsize=7, ha="center")
    ax_c.axhline(0.005, color="#666666", linestyle="--", lw=1)
    ax_c.set_xlabel("Blank-subtracted area (x1000)")
    ax_c.set_ylabel("Decoy/target area ratio")
    ax_c.set_title("C. Target-specific decoy risk is low", loc="left", fontweight="bold")
    ax_c.text(0.02, 0.93, f"max={max_decoy:.4f}", transform=ax_c.transAxes, fontsize=9)
    ax_c.grid(color="#eeeeee", linewidth=0.6)

    y = list(range(len(pe_points)))
    ax_d.axvline(0, color="#666666", lw=1, linestyle="--")
    for yi, point in zip(y, pe_points):
        if point.low is not None and point.high is not None:
            ax_d.plot([point.low, point.high], [yi, yi], color="#7f4c8a", lw=2.2)
        ax_d.scatter([point.delta], [yi], color="#7f4c8a", s=50, zorder=3)
        ax_d.text(point.delta, yi + 0.18, f"{point.delta:+.3f}", fontsize=8, ha="center")
    ax_d.set_yticks(y, [p.label for p in pe_points])
    ax_d.invert_yaxis()
    ax_d.set_xlabel("Mean-DB delta (LMG1810 - AE1409)")
    ax_d.set_title("D. PE-driver sensitivity", loc="left", fontweight="bold")
    ax_d.grid(axis="x", color="#dddddd", linewidth=0.7)

    fig.suptitle("Figure 5 draft. PE-driver candidate evidence closure", fontsize=15, fontweight="bold")
    out_base = out_dir / "figures" / "Figure_5_PE_driver_closure_v0"
    savefig(fig, out_base)
    summary = {
        "pe7_count": str(n),
        "human_pass": f"{human}/{n}",
        "fatty_acyl_support": f"{fatty}/{n}",
        "headgroup_support": f"{head}/{n}",
        "blank_fraction_zero": f"{blank_zero}/{n}",
        "xic_pass": f"{xic_pass}/{n}",
        "max_decoy_to_target_ratio": f"{max_decoy:.6f}",
        "no_AE1409_near_mz_rt": f"{no_ae}/{n}",
    }
    if presence:
        row = presence[0]
        for key in row:
            summary[f"presence_{key}"] = row[key]
    return [out_base.with_suffix(".png"), out_base.with_suffix(".pdf")], summary


def figure_captions_text() -> str:
    return """# Figure Captions v0

## Figure 1. Evidence-tiered MS/MS lipid structural-trait workflow

The workflow separates AI-usable MS/MS query spectra, strict spectral retrieval, lipid candidate-trait evidence, blank-aware MS1 XIC abundance anchoring, PE-driver risk closure and DreaMS candidate-trait consistency. The key boundary is that identity, trait, abundance and AI consistency are separate evidence layers; candidate evidence remains candidate evidence unless externally or manually curated.

## Figure 4. Q1 abundance anchoring supports a PE-driven unsaturation signal

Blank-aware Q1 MS1 XIC relative abundance anchoring supports higher abundance-weighted mean double bonds and unsaturation index in LMG1810, while the PUFA-chain-like fraction diverges and remains secondary. Feature collapse, target-specific blank subtraction and Q2 class-normalization sensitivity preserve the mean-DB direction. PE-exclusion sensitivity shows that the mean-DB signal is PE-driver dominated rather than class-universal. Q1 is a relative abundance anchoring layer, not absolute quantification or confirmed molecular abundance.

## Figure 5. PE-driver candidate evidence closure

Seven LMG1810 PE high-driver candidates pass the evidence checklist for human-reviewed candidate-trait use, fatty-acyl/chain support, XIC support, low blank risk and low target-specific decoy burden. Dropping all seven PE high-driver targets weakens the global Q1 mean-DB direction and makes the confidence interval cross zero, supporting a PE-driver-dominated candidate-trait interpretation. This does not confirm PE molecular identity or a PE mechanism.

## Figure 6. DreaMS supports PE high-DB trait consistency under scope governance

DreaMS negative-mode predictions support high-DB PE spectral-trait consistency in both Q1 PE high-drivers and matched LMG1810 PE non-driver controls. Thus, DreaMS supports structural-trait consistency, while Q1 MS1 abundance anchoring determines driver status. DreaMS is not used as a release-grade annotation model, molecular identity confirmation layer or PE-driver classifier.
"""


def results_draft_text() -> str:
    return """# Results Draft v0

## 1. An auditable latest-LSH MS/MS query layer

We first rebuilt the analysis around the latest Pipeline1/Pipeline2 AI-usable query layer. This layer contains 830,423 latest-LSH representative MS/MS spectra with explicit spectrum-level provenance and downstream linkage to retrieval and trait analyses. We treat this as an auditable query layer rather than as a uniform molecular-truth layer: spectra can support strict retrieval, candidate-trait extraction, abundance anchoring or model-consistency checks, but those evidence types are not interchangeable (Figure 1).

This distinction matters because the manuscript asks whether lipid structural-trait signal can be recovered when exact molecular identification is incomplete. The query layer therefore defines the common substrate for all later evidence layers: strict retrieval uses it to test candidate ranking, lipid-focused retrieval uses it to expand structural-trait candidates, Q1 uses a constrained subset for blank-aware MS1 XIC abundance anchoring, and DreaMS is used only as a scoped candidate-trait consistency layer.

## 2. Strict molecular retrieval is harder in LMG1810

Under the fixed latest-LSH query set, the cold-water LMG1810 deployment remained a harder strict spectral retrieval domain than AE1409. The active general retrieval library V1.0 analysis showed lower threshold pass rates for LMG1810 than AE1409, and the combined branch retained the same direction. We interpret this as deployment-domain retrieval difficulty, not as proof that LMG1810 molecules are absent from the library (Figure 2).

This retrieval result establishes the central tension of the manuscript. If strict molecular retrieval alone were treated as the only usable evidence, the harder cold-domain deployment would appear less informative. The following sections test whether structural lipid-trait signal remains recoverable when strict retrieval is separated from candidate-trait and abundance-anchored evidence.

## 3. Dual-branch retrieval expands lipid structural-trait evidence

We next separated strict general retrieval from lipid-focused candidate-trait expansion. The general branch preserves the strict retrieval baseline, whereas the lipid-focused branch expands lipid class and double-bond candidate evidence, including extension-only candidates that are not promoted to confirmed molecular identity. Parser correction then converts candidate names into controlled trait fields such as lipid class, total double bonds, chain-level double-bond features and PUFA-chain-like flags (Figure 3).

The dual-branch result is therefore not an identity claim. Its role is to broaden candidate structural-trait evidence under an explicit boundary: lipid branch candidates can contribute class and double-bond candidate traits, but they do not replace strict identity retrieval or external curation.

## 4. Q1 MS1 abundance anchoring supports a PE-driven unsaturation signal

The main quantitative result comes from Experiment9Q/Q1, where lipid candidate traits were anchored to blank-aware MS1 XIC relative abundance. In the target-specific blank-subtracted Q1 contrast, LMG1810 showed higher abundance-weighted mean double bonds than AE1409 (delta +0.7215, 95 percent CI +0.2110 to +1.3374) and a higher abundance-weighted unsaturation index (delta +0.0155, 95 percent CI +0.0033 to +0.0299). In contrast, PUFA-chain-like fraction moved in the opposite direction (delta -0.2660, 95 percent CI -0.3951 to -0.1323), so it remains a divergent secondary metric rather than evidence for confirmed higher PUFA abundance (Figure 4).

The mean-DB direction was stable across feature collapse, target-specific blank subtraction and Q2 class-normalization sensitivity, but the risk closure analysis showed that this was not a class-universal lipid remodeling signal. Removing all seven PE high-driver candidates reduced the mean-DB delta and made the confidence interval cross zero. We therefore describe the Q1 result as a PE-driver-dominated, blank-aware, relative abundance-anchored candidate-trait signal, not as absolute quantification or confirmed molecular abundance (Figures 4 and 5).

## 5. DreaMS supports PE high-DB spectral-trait consistency, not driver identity

DreaMS was used only after freezing its role as a non-release paper-class candidate-trait consistency layer. In the PE negative Q1 case set, DreaMS predictions and lipid candidate annotations supported high-DB PE spectral-trait consistency in both Q1 PE high-drivers and matched LMG1810 PE non-driver controls. This agreement supports the structural-trait interpretation of the PE spectra, but it does not determine which PE candidates are abundance drivers (Figure 6).

This separation is essential. DreaMS asks whether an MS/MS spectrum appears high-DB-like within a scoped PE negative model face. Q1 asks whether the candidate contributes to the abundance-weighted deployment contrast. Candidate retrieval asks whether the lipid branch annotation supports a PE high-DB trait. Only the combination supports the PE-driver candidate-trait story, and none of the layers confirms molecular identity.

## 6. Evidence governance prevents overclaiming

The final layer of the workflow is claim governance. We explicitly separated candidate-trait evidence, relative abundance anchoring, DreaMS consistency, diagnostic faces and out-of-scope lipid classes. The claim-evidence matrix blocks forbidden interpretations: Q1 is not Holm-style absolute quantification, DreaMS is not a release-grade annotation engine, positive-ion exact DB models are not used for main claims, extension-only candidates are not confirmed IDs, and the Q1 mean-DB signal is not class-universal.

This governance is part of the scientific result. The workflow recovers a biologically interpretable PE-driven unsaturation structural-trait signal under incomplete exact identification, but it does so by keeping evidence layers separate rather than collapsing candidate retrieval, MS1 abundance anchoring and AI predictions into molecular truth.
"""


def manuscript_v0_text() -> str:
    return f"""# Manuscript v0 Draft

## Working Title

Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification

## Abstract

Marine lipidomics often relies on confident molecular identification, yet MS/MS spectral retrieval can deteriorate across environmental and technical domains. We reanalysed MTBLS2838 using an evidence-tiered workflow that separates strict spectral retrieval, lipid structural-trait candidate evidence, MS1 abundance anchoring and AI model-scope governance. The workflow operated on 830,423 latest-LSH representative MS/MS spectra with explicit spectrum-level provenance. LMG1810 showed harder strict retrieval than AE1409, but blank-aware MS1 abundance anchoring supported higher mean double bonds and unsaturation index in LMG1810. Risk closure showed that the Q1 mean-DB signal was PE-driver dominated rather than class-universal, while PUFA-chain-like fraction diverged and remained secondary. DreaMS provided non-release paper-class candidate-trait consistency, supporting high-DB PE spectral traits without confirming molecular identity or driver status. This framework recovers auditable lipid structural-trait signals under incomplete molecular identification while explicitly preventing overclaiming of candidate and AI-derived evidence.

{results_draft_text()}

## Discussion Skeleton

The manuscript should argue that exact molecular identification and ecological lipid structural-trait recovery are related but separable. LMG1810 is harder for strict retrieval, yet candidate traits can still be abundance anchored. The recovered Q1 signal is PE-driver dominated, not class-universal. DreaMS strengthens the PE high-DB spectral-trait interpretation, but only as scoped consistency evidence. The broader contribution is the governed workflow: it recovers signal while preventing candidate and model evidence from being overclaimed as molecular truth.

## Methods Skeleton

- Latest-LSH Pipeline1/Pipeline2 query layer and spectrum linkage.
- Active general retrieval library V1.0 and strict retrieval comparison.
- Dual-branch candidate retrieval and lipid trait parsing.
- Experiment9Q/Q1 blank-aware MS1 XIC relative abundance anchoring.
- Sample/deployment bootstrap and fixed sensitivity analyses.
- Feature collapse, target-specific blank, decoy and Q2 sensitivity.
- PE high-driver dossier and AE1409 non-detection audit.
- DreaMS paper-class candidate-trait consistency governance.
- Claim-evidence, source/license and out-of-scope governance.
"""


def supplementary_index_rows() -> list[dict[str, str]]:
    return [
        {"table_id": "Table S1", "title": "Claim-evidence matrix", "file": "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv", "role": "Primary claim boundary map"},
        {"table_id": "Table S2", "title": "Statistical closure", "file": "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md", "role": "Q1 endpoint and inference boundary"},
        {"table_id": "Table S3", "title": "DreaMS model scope", "file": "Supplementary_Table_DreaMS_paper_class_model_scope.tsv", "role": "Conditional, diagnostic, weak and out-of-scope faces"},
        {"table_id": "Table S4", "title": "Public-only DreaMS benchmark", "file": "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv", "role": "Public reproducibility caution"},
        {"table_id": "Table S5", "title": "Source/license summary", "file": "source_license_summary.tsv", "role": "Public/restricted/internal source status"},
        {"table_id": "Table S6", "title": "Parser correction audit", "file": "parser correction artifacts", "role": "Trait semantic validation"},
        {"table_id": "Table S7", "title": "Q1 hardening sensitivity", "file": "q1_pe_skeptical_reviewer_sensitivity.tsv", "role": "PE-driver and robustness stress tests"},
        {"table_id": "Table S8", "title": "PE 7 dossier summary", "file": "PE_7 evidence and expert review sheets", "role": "PE high-driver evidence closure"},
        {"table_id": "Table S9", "title": "Out-of-scope policy", "file": "DreaMS scope/governance tables", "role": "Prevents overclaiming unvalidated model faces"},
    ]


def mirror_output(output_dir: Path, knowledge_dir: Path) -> None:
    knowledge_dir.mkdir(parents=True, exist_ok=True)
    for src in output_dir.iterdir():
        dst = knowledge_dir / src.name
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)


def copy_sources(output_dir: Path) -> list[Path]:
    copied: list[Path] = []
    sources = [
        ASSEMBLY_V2 / "MANUSCRIPT_MAIN_STORY_4_SENTENCES.md",
        ASSEMBLY_V2 / "RESULTS_OUTLINE_6_SECTION_V2.md",
        ASSEMBLY_V2 / "FORBIDDEN_CLAIMS_WRITING_CHECKLIST.md",
        ASSEMBLY_V2 / "REVIEWER_QA_PREP_V1.md",
        ASSEMBLY_V2 / "MANUSCRIPT_WRITING_PHASE_LOCK_V2.md",
        FREEZE / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv",
        FREEZE / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md",
        FREEZE / "source_license_summary.tsv",
        DREAMS / "PE_negative_Q1_layer_decomposition_figure_final_v1.pdf",
        DREAMS / "PE_negative_Q1_layer_decomposition_figure_final_v1.png",
        Q1 / "experiment9Q_risk_closure_figure_v2.pdf",
        Q1 / "experiment9Q_publication_figure_v2.pdf",
        Q1_LOCK / "EXPERIMENT9Q_Q1_V1_LOCK_REPORT_20260604.md",
        Q1_LOCK / "Q1_MAIN_TEXT_ADMISSION_POLICY_V1.md",
        Q1_LOCK / "q1_pe_skeptical_reviewer_sensitivity.tsv",
        Q1 / "target_blank_subtracted_deployment_bootstrap_contrast.tsv",
        Q1 / "PE_7_evidence_checklist.tsv",
        Q1 / "PE_MH_neg_fragment_plausibility_audit.tsv",
        Q1 / "PE_MH_neg_decoy_blank_peakshape_review.tsv",
        Q1 / "PE_high_driver_AE1409_non_detection_deep_audit.tsv",
    ]
    dst_dir = output_dir / "source_freeze_artifacts"
    dst_dir.mkdir(parents=True, exist_ok=True)
    for src in sources:
        if src.exists():
            dst = dst_dir / src.name
            shutil.copy2(src, dst)
            copied.append(dst)
    return copied


def assemble(output_dir: Path, knowledge_dir: Path | None) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    fig1_paths = draw_figure1(output_dir)
    fig4_paths, fig4_summary = draw_figure4(output_dir)
    fig5_paths, fig5_summary = draw_figure5(output_dir)

    write_text(output_dir / "MANUSCRIPT_V0_DRAFT.md", manuscript_v0_text())
    write_text(output_dir / "RESULTS_DRAFT_V0.md", results_draft_text())
    write_text(output_dir / "FIGURE_CAPTIONS_V0.md", figure_captions_text())
    write_tsv(output_dir / "SUPPLEMENTARY_TABLES_READY_INDEX_V0.tsv", supplementary_index_rows())

    figure_status = [
        {"figure_id": "Figure 1", "file_png": str(fig1_paths[0]), "file_pdf": str(fig1_paths[1]), "status": "draft_drawn"},
        {"figure_id": "Figure 2", "file_png": "", "file_pdf": "", "status": "pending_draw_from_frozen_retrieval_outputs"},
        {"figure_id": "Figure 3", "file_png": "", "file_pdf": "", "status": "pending_draw_from_frozen_dual_branch_outputs"},
        {"figure_id": "Figure 4", "file_png": str(fig4_paths[0]), "file_pdf": str(fig4_paths[1]), "status": "draft_drawn"},
        {"figure_id": "Figure 5", "file_png": str(fig5_paths[0]), "file_pdf": str(fig5_paths[1]), "status": "draft_drawn"},
        {
            "figure_id": "Figure 6",
            "file_png": str(DREAMS / "PE_negative_Q1_layer_decomposition_figure_final_v1.png"),
            "file_pdf": str(DREAMS / "PE_negative_Q1_layer_decomposition_figure_final_v1.pdf"),
            "status": "existing_dreams_freeze_figure",
        },
    ]
    write_tsv(output_dir / "FIGURE_STATUS_V0.tsv", figure_status)

    copied = copy_sources(output_dir)
    report = f"""# Manuscript v0 Assembly Report

Generated: {generated_at}

## Status

This package starts manuscript v0 from frozen evidence. It generated Figure 1, Figure 4 and Figure 5 drafts, reused the existing DreaMS Figure 6 freeze artifact, and wrote Results/Manuscript v0 text.

No new experiments were run. No DreaMS model was trained. No locked test was opened.

## Core Scientific Line

Under incomplete exact lipid identification and harder LMG1810 strict retrieval, an evidence-tiered, blank-aware, abundance-anchored and AI-governed MS/MS workflow recovers a PE-driven lipid unsaturation structural-trait signal.

## Figure 4 Key Values

- Mean DB delta: {fig4_summary.get('mean_db_delta')} ({fig4_summary.get('mean_db_ci')})
- Unsaturation index delta: {fig4_summary.get('ui_delta')}
- PUFA-chain-like delta: {fig4_summary.get('pufa_like_delta')}

## Figure 5 Key Values

- PE high-driver candidates: {fig5_summary.get('pe7_count')}
- Human pass: {fig5_summary.get('human_pass')}
- Fatty-acyl support: {fig5_summary.get('fatty_acyl_support')}
- Headgroup support: {fig5_summary.get('headgroup_support')}
- Blank fraction zero: {fig5_summary.get('blank_fraction_zero')}
- XIC pass: {fig5_summary.get('xic_pass')}
- Maximum decoy/target area ratio: {fig5_summary.get('max_decoy_to_target_ratio')}
- No AE1409 near m/z/RT Q1 counterpart: {fig5_summary.get('no_AE1409_near_mz_rt')}

## Boundary

Candidate evidence remains candidate evidence. Q1 is relative abundance anchoring, not absolute quantification. DreaMS is non-release PE high-DB trait consistency evidence, not identity confirmation or driver classification.
"""
    write_text(output_dir / "MANUSCRIPT_V0_ASSEMBLY_REPORT.md", report)

    files = [p for p in output_dir.rglob("*") if p.is_file()]
    manifest = {
        "generated_at_utc": generated_at,
        "output_dir": str(output_dir),
        "phase": "manuscript_v0_assembly",
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion_started": False,
        "figures_drafted": ["Figure 1", "Figure 4", "Figure 5"],
        "figure6_reused_from_dreams_freeze": True,
        "copied_source_artifacts": [str(p) for p in copied],
        "core_boundary": "candidate evidence remains candidate evidence; Q1 is not absolute quantification; DreaMS is non-release consistency layer",
        "outputs": [{"path": str(p), "sha256": sha256(p), "bytes": p.stat().st_size} for p in sorted(files)],
    }
    write_text(output_dir / "MANUSCRIPT_V0_MANIFEST.json", json.dumps(manifest, indent=2, ensure_ascii=False))

    if knowledge_dir is not None:
        mirror_output(output_dir, knowledge_dir)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--knowledge-dir", type=Path)
    args = parser.parse_args()
    assemble(args.output_dir, args.knowledge_dir)


if __name__ == "__main__":
    main()
