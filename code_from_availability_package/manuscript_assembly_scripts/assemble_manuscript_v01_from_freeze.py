#!/usr/bin/env python
"""Build manuscript v0.1 artifacts from frozen evidence packages.

This is a writing-phase assembly script. It draws Figure 2 and Figure 3 from
frozen retrieval/branch-summary tables, copies already frozen Figure 1/4/5/6
artifacts, and writes expanded Results, Methods, Discussion, captions, and a
manifest. It does not run scientific experiments, train models, open locked
tests, or change claim boundaries.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import shutil
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


ROOT = Path(r"E:\Claude")
PROJECT = ROOT / "A4" / "MTBLS2838" / "AI-Usable"
ACTIVE = (
    PROJECT
    / "Pipeline2"
    / "output"
    / "MTBLS2838"
    / "library_branch_comparison_latest_lsh_AE1409_LMG1810"
    / "active_general_v1_20260603"
)
ACTIVE_COMBINED = ACTIVE / "combined"
ACTIVE_DECOY = ACTIVE / "decoy_mass_shift" / "calibration"
V0 = ROOT / "generated_libraries" / "MANUSCRIPT_V0_20260610"
FREEZE = ROOT / "generated_libraries" / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_20260610"
DREAMS = (
    ROOT
    / "generated_libraries"
    / "paper_class_scope_hardening_v1_20260609"
    / "DREAMS_PAPER_INTEGRATION_FREEZE_V1"
)

OUT = ROOT / "generated_libraries" / "MANUSCRIPT_V0_1_20260610"
KNOWLEDGE_OUT = PROJECT / "knowledge" / "MANUSCRIPT_V0_1_20260610"


def read_tsv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(path)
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


def fnum(value: str | float | int | None) -> float:
    if value is None or value == "":
        return 0.0
    try:
        parsed = float(value)
    except ValueError:
        return 0.0
    if math.isnan(parsed) or math.isinf(parsed):
        return 0.0
    return parsed


def pct(value: str | float | int | None, digits: int = 1) -> str:
    return f"{100.0 * fnum(value):.{digits}f}%"


def kint(value: str | float | int | None) -> str:
    return f"{int(round(fnum(value))):,}"


def rows_by(rows: list[dict[str, str]], key: str) -> dict[str, dict[str, str]]:
    return {row[key]: row for row in rows}


def deployment_rows(rows: list[dict[str, str]], deployment: str) -> list[dict[str, str]]:
    return [row for row in rows if row.get("deployment") == deployment]


def branch_row(rows: list[dict[str, str]], deployment: str, branch_id: str) -> dict[str, str]:
    for row in rows:
        if row.get("deployment") == deployment and row.get("branch_id") == branch_id:
            return row
    raise KeyError((deployment, branch_id))


def savefig(fig: plt.Figure, out_base: Path) -> list[Path]:
    out_base.parent.mkdir(parents=True, exist_ok=True)
    png = out_base.with_suffix(".png")
    pdf = out_base.with_suffix(".pdf")
    fig.savefig(png, dpi=260, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    return [png, pdf]


def draw_figure2(out_dir: Path, branch: list[dict[str, str]], strategy: list[dict[str, str]], decoy: list[dict[str, str]], strict_projection: list[dict[str, str]]) -> list[Path]:
    colors = {"AE1409": "#3b6ea8", "LMG1810": "#c05a2b"}
    deployments = ["AE1409", "LMG1810"]
    general_id = "active_general_retrieval_library_v1_0"

    fig, axes = plt.subplots(2, 2, figsize=(13.6, 8.0))
    fig.patch.set_facecolor("white")
    fig.suptitle("Figure 2. LMG1810 is a harder strict-retrieval domain", fontsize=16, fontweight="bold", y=0.99)

    ax = axes[0, 0]
    x = [0, 1]
    width = 0.34
    target = [fnum(rows_by(decoy, "deployment")[d]["target_threshold_rate"]) for d in deployments]
    dec = [fnum(rows_by(decoy, "deployment")[d]["decoy_threshold_rate"]) for d in deployments]
    ax.bar([i - width / 2 for i in x], [v * 100 for v in target], width=width, color=[colors[d] for d in deployments], label="target")
    ax.bar([i + width / 2 for i in x], [v * 100 for v in dec], width=width, color="#bdbdbd", label="mass-shift decoy")
    ax.set_xticks(x, deployments)
    ax.set_ylabel("Threshold pass rate (%)")
    ax.set_title("A. Strict threshold retrieval is lower in LMG1810", loc="left", fontsize=11, fontweight="bold")
    ax.set_ylim(0, 60)
    ax.legend(frameon=False, fontsize=9)
    for i, v in enumerate(target):
        ax.text(i - width / 2, v * 100 + 1.2, f"{v * 100:.1f}%", ha="center", fontsize=9)
    for i, v in enumerate(dec):
        ax.text(i + width / 2, v * 100 + 1.2, f"{v * 100:.1f}%", ha="center", fontsize=9, color="#555555")

    ax = axes[0, 1]
    measures = ["General\ncandidate", "General\nthreshold", "Combined\nthreshold"]
    x = range(len(measures))
    for offset, dep in zip([-0.18, 0.18], deployments):
        g = branch_row(branch, dep, general_id)
        s = rows_by(strategy, "deployment")[dep]
        vals = [
            fnum(g["candidate_available_rate"]),
            fnum(g["threshold_pass_rate"]),
            fnum(s["combined_threshold_pass_rate"]),
        ]
        ax.bar([i + offset for i in x], [v * 100 for v in vals], width=0.34, color=colors[dep], label=dep)
    ax.set_xticks(list(x), measures)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Queries (%)")
    ax.set_title("B. Candidate generation remains broad, but strict pass rates differ", loc="left", fontsize=11, fontweight="bold")
    ax.legend(frameon=False, fontsize=9)

    ax = axes[1, 0]
    projection = {row["projection_status"]: int(row["n"]) for row in strict_projection}
    vals = [projection.get("source_scan_match", 0), projection.get("no_match", 0)]
    labels = ["source-scan\nstrict label bridge", "no source-scan\nstrict label bridge"]
    ax.bar(labels, vals, color=["#5aa469", "#d07b43"])
    ax.set_yscale("log")
    ax.set_ylabel("Rows (log scale)")
    ax.set_title("C. Strict-label bridge is sparse in the latest-LSH layer", loc="left", fontsize=11, fontweight="bold")
    for i, v in enumerate(vals):
        ax.text(i, v * 1.25, f"{v:,}", ha="center", fontsize=9)

    ax = axes[1, 1]
    ax.set_axis_off()
    ax.set_title("D. Interpretation boundary", loc="left", fontsize=11, fontweight="bold")
    note = (
        "Retrieval harder does not mean signal absent.\n\n"
        f"AE1409 strict threshold rate: {pct(target[0])}\n"
        f"LMG1810 strict threshold rate: {pct(target[1])}\n\n"
        "The strict retrieval layer measures exact-library\n"
        "candidate difficulty. Downstream lipid trait and Q1\n"
        "MS1 anchoring layers ask a different question:\n"
        "whether abundance-anchored structural traits remain\n"
        "recoverable under incomplete molecular retrieval."
    )
    ax.text(0.02, 0.92, note, va="top", ha="left", fontsize=10.5, linespacing=1.35)
    ax.text(
        0.02,
        0.06,
        "Boundary: threshold hits are candidate retrieval evidence, not confirmed molecular identity.",
        va="bottom",
        ha="left",
        fontsize=9,
        color="#5b2c2c",
        fontweight="bold",
    )

    fig.tight_layout(rect=[0, 0, 1, 0.96])
    return savefig(fig, out_dir / "figures" / "Figure_2_strict_retrieval_harder_v0_1")


def draw_figure3(out_dir: Path, branch: list[dict[str, str]], strategy: list[dict[str, str]]) -> list[Path]:
    colors = {"AE1409": "#3b6ea8", "LMG1810": "#c05a2b"}
    deployments = ["AE1409", "LMG1810"]
    general_id = "active_general_retrieval_library_v1_0"
    lipid_id = "lipid_specific_trait_branch_v0_8"
    fig, axes = plt.subplots(2, 2, figsize=(13.6, 8.2))
    fig.patch.set_facecolor("white")
    fig.suptitle("Figure 3. A lipid-focused branch expands candidate-trait evidence without replacing strict retrieval", fontsize=15.5, fontweight="bold", y=0.99)

    ax = axes[0, 0]
    categories = ["General\nbranch", "Lipid trait\nbranch", "Combined\nstrategy"]
    x = range(len(categories))
    for offset, dep in zip([-0.18, 0.18], deployments):
        g = branch_row(branch, dep, general_id)
        l = branch_row(branch, dep, lipid_id)
        s = rows_by(strategy, "deployment")[dep]
        vals = [fnum(g["candidate_available_rate"]), fnum(l["candidate_available_rate"]), fnum(s["combined_candidate_available_rate"])]
        ax.bar([i + offset for i in x], [v * 100 for v in vals], width=0.34, color=colors[dep], label=dep)
    ax.set_xticks(list(x), categories)
    ax.set_ylabel("Candidate-available queries (%)")
    ax.set_ylim(0, 100)
    ax.set_title("A. Combined strategy increases query-level availability", loc="left", fontsize=11, fontweight="bold")
    ax.legend(frameon=False, fontsize=9)

    ax = axes[0, 1]
    x = [0, 1]
    ext_gain = [fnum(rows_by(strategy, "deployment")[d]["extension_only_gain_rate"]) for d in deployments]
    db_rate = [fnum(rows_by(strategy, "deployment")[d]["combined_db_evidence_query_rate"]) for d in deployments]
    ax.bar([i - 0.18 for i in x], [v * 100 for v in ext_gain], width=0.34, color=[colors[d] for d in deployments], label="extension-only gain")
    ax.bar([i + 0.18 for i in x], [v * 100 for v in db_rate], width=0.34, color="#7aa974", label="combined DB evidence")
    ax.set_xticks(x, deployments)
    ax.set_ylim(0, 45)
    ax.set_ylabel("Queries (%)")
    ax.set_title("B. Lipid branch adds extension-only and DB-trait evidence", loc="left", fontsize=11, fontweight="bold")
    ax.legend(frameon=False, fontsize=9)
    for i, v in enumerate(ext_gain):
        ax.text(i - 0.18, v * 100 + 0.8, f"{v * 100:.1f}%", ha="center", fontsize=9)

    ax = axes[1, 0]
    class_cov = [fnum(rows_by(strategy, "deployment")[d]["combined_lipid_class_coverage"]) for d in deployments]
    inchikey = [fnum(rows_by(strategy, "deployment")[d]["combined_unique_candidate_inchikeys"]) / 1000.0 for d in deployments]
    db_rows = [fnum(rows_by(strategy, "deployment")[d]["combined_double_bond_evidence_rows"]) / 100000.0 for d in deployments]
    subcats = ["Lipid classes", "Unique InChIKeys\n(x1000)", "DB evidence rows\n(x100,000)"]
    x = range(len(subcats))
    for offset, dep, vals in zip(
        [-0.18, 0.18],
        deployments,
        [[class_cov[0], inchikey[0], db_rows[0]], [class_cov[1], inchikey[1], db_rows[1]]],
    ):
        ax.bar([i + offset for i in x], vals, width=0.34, color=colors[dep], label=dep)
    ax.set_xticks(list(x), subcats)
    ax.set_title("C. Candidate-trait branch broadens lipid evidence space", loc="left", fontsize=11, fontweight="bold")
    ax.legend(frameon=False, fontsize=9)

    ax = axes[1, 1]
    ax.set_axis_off()
    ax.set_title("D. Evidence-tier interpretation", loc="left", fontsize=11, fontweight="bold")
    boxes = [
        ("Strict retrieval", "exact-library candidate\nranking baseline", 0.06, 0.68, "#f3f0ff"),
        ("Lipid trait branch", "class/DB candidate traits;\nin-silico extension allowed", 0.53, 0.68, "#edf7ee"),
        ("Extension-only", "hypothesis-generating\ncandidate-trait evidence", 0.06, 0.30, "#fff4de"),
        ("Q1 anchoring", "relative MS1 abundance\ntrait weighting", 0.53, 0.30, "#fce8e6"),
    ]
    for title, text, x0, y0, color in boxes:
        patch = FancyBboxPatch((x0, y0), 0.37, 0.20, boxstyle="round,pad=0.02,rounding_size=0.02", facecolor=color, edgecolor="#444444", linewidth=1.0)
        ax.add_patch(patch)
        ax.text(x0 + 0.185, y0 + 0.135, title, ha="center", va="center", fontsize=10.5, fontweight="bold")
        ax.text(x0 + 0.185, y0 + 0.060, text, ha="center", va="center", fontsize=8.8)
    ax.add_patch(FancyArrowPatch((0.43, 0.78), (0.53, 0.78), arrowstyle="-|>", mutation_scale=12, linewidth=1.0, color="#444444"))
    ax.add_patch(FancyArrowPatch((0.24, 0.68), (0.24, 0.50), arrowstyle="-|>", mutation_scale=12, linewidth=1.0, color="#444444"))
    ax.add_patch(FancyArrowPatch((0.71, 0.68), (0.71, 0.50), arrowstyle="-|>", mutation_scale=12, linewidth=1.0, color="#444444"))
    ax.text(0.50, 0.07, "Boundary: expansion improves candidate-trait evidence, not confirmed lipid identity.", ha="center", fontsize=9.2, fontweight="bold", color="#5b2c2c")

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    return savefig(fig, out_dir / "figures" / "Figure_3_dual_branch_candidate_trait_evidence_v0_1")


def copy_existing_figures(out_dir: Path) -> list[Path]:
    copied: list[Path] = []
    figure_pairs = [
        (V0 / "figures" / "Figure_1_evidence_tiered_workflow_v0.png", out_dir / "figures" / "Figure_1_evidence_tiered_workflow_v0.png"),
        (V0 / "figures" / "Figure_1_evidence_tiered_workflow_v0.pdf", out_dir / "figures" / "Figure_1_evidence_tiered_workflow_v0.pdf"),
        (V0 / "figures" / "Figure_4_Q1_abundance_anchoring_v0.png", out_dir / "figures" / "Figure_4_Q1_abundance_anchoring_v0.png"),
        (V0 / "figures" / "Figure_4_Q1_abundance_anchoring_v0.pdf", out_dir / "figures" / "Figure_4_Q1_abundance_anchoring_v0.pdf"),
        (V0 / "figures" / "Figure_5_PE_driver_closure_v0.png", out_dir / "figures" / "Figure_5_PE_driver_closure_v0.png"),
        (V0 / "figures" / "Figure_5_PE_driver_closure_v0.pdf", out_dir / "figures" / "Figure_5_PE_driver_closure_v0.pdf"),
        (DREAMS / "PE_negative_Q1_layer_decomposition_figure_final_v1.png", out_dir / "figures" / "Figure_6_PE_Q1_DreaMS_layer_decomposition_v0.png"),
        (DREAMS / "PE_negative_Q1_layer_decomposition_figure_final_v1.pdf", out_dir / "figures" / "Figure_6_PE_Q1_DreaMS_layer_decomposition_v0.pdf"),
    ]
    for src, dst in figure_pairs:
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(dst)
    return copied


def build_values(branch: list[dict[str, str]], strategy: list[dict[str, str]], decoy: list[dict[str, str]]) -> dict[str, str]:
    general_id = "active_general_retrieval_library_v1_0"
    lipid_id = "lipid_specific_trait_branch_v0_8"
    out: dict[str, str] = {}
    for dep in ["AE1409", "LMG1810"]:
        g = branch_row(branch, dep, general_id)
        l = branch_row(branch, dep, lipid_id)
        s = rows_by(strategy, "deployment")[dep]
        d = rows_by(decoy, "deployment")[dep]
        out[f"{dep}_query_count"] = kint(s["query_count"])
        out[f"{dep}_general_avail"] = pct(g["candidate_available_rate"], 2)
        out[f"{dep}_strict_threshold"] = pct(g["threshold_pass_rate"], 2)
        out[f"{dep}_decoy_threshold"] = pct(d["decoy_threshold_rate"], 2)
        out[f"{dep}_lipid_avail"] = pct(l["candidate_available_rate"], 2)
        out[f"{dep}_combined_avail"] = pct(s["combined_candidate_available_rate"], 2)
        out[f"{dep}_extension_gain"] = pct(s["extension_only_gain_rate"], 2)
        out[f"{dep}_combined_threshold"] = pct(s["combined_threshold_pass_rate"], 2)
        out[f"{dep}_db_evidence"] = pct(s["combined_db_evidence_query_rate"], 2)
        out[f"{dep}_inchikeys"] = kint(s["combined_unique_candidate_inchikeys"])
        out[f"{dep}_lipid_classes"] = kint(s["combined_lipid_class_coverage"])
    return out


def build_results_text(v: dict[str, str]) -> str:
    return f"""# Results Draft v0.1

## 1. An auditable latest-LSH MS/MS query layer

**Question.** The first question was not whether a single annotation tool could identify every lipid, but whether the MTBLS2838 MS/MS corpus could be represented as an auditable query layer that preserves scan-level provenance. Without this layer, downstream disagreements between retrieval, lipid candidates, Q1 abundance anchoring and DreaMS predictions would be impossible to interpret.

**Design and data layer.** We rebuilt the analysis around the latest-LSH representative MS/MS layer, retaining 830,423 representative spectra and linking the working spectra to stable identifiers, deployment metadata and MGF-exportable records. This layer was treated as the query substrate for strict retrieval, lipid-trait candidate expansion, Q1 abundance anchoring and model-scope governance. The analysis therefore began from a data-product contract rather than a single annotation result.

**Result.** The resulting query layer made two operations possible. First, it separated query-level spectrum handling from candidate labels and model predictions. Second, it allowed later results to be traced back to specific source files, scan or spectrum identifiers, ion mode and candidate-evidence strata. This auditability was essential because the study intentionally compares evidence layers that answer different questions: exact-library retrieval, candidate structural traits, relative MS1 abundance anchoring and learned spectral-trait consistency.

**Boundary.** This layer is not itself a lipid identification result. A representative spectrum, a linked MGF entry or a candidate row remains a data object until supported by a defined evidence tier. Throughout the manuscript we therefore use "candidate-trait evidence" rather than "identified lipid" unless an identity-confirming evidence source is explicitly present.

## 2. Strict molecular retrieval is harder in LMG1810

**Question.** We next asked whether the cold-water LMG1810 deployment behaved as a harder strict molecular retrieval domain than AE1409. This matters because a domain with poorer exact-library retrieval can still contain recoverable structural-trait signal if the analysis does not collapse all evidence into a binary identified/unidentified outcome.

**Design and data layer.** The strict layer used the active general retrieval library v1.0 as the exact-library candidate baseline. AE1409 contributed {v['AE1409_query_count']} latest-LSH query spectra and LMG1810 contributed {v['LMG1810_query_count']} query spectra in this frozen comparison. We evaluated query-level candidate availability, threshold-pass retrieval rates and a mass-shift decoy proxy. The decoy analysis was used only as a threshold-risk diagnostic, not as a replacement for manual curation or a complete target-decoy FDR.

**Result.** Candidate generation was broad in both deployments, with active-general candidate availability of {v['AE1409_general_avail']} in AE1409 and {v['LMG1810_general_avail']} in LMG1810. However, the stricter threshold-pass rate was lower in LMG1810: {v['LMG1810_strict_threshold']} versus {v['AE1409_strict_threshold']} in AE1409. The mass-shift decoy proxy was also high in both deployments ({v['AE1409_decoy_threshold']} in AE1409 and {v['LMG1810_decoy_threshold']} in LMG1810), reinforcing that thresholded strict hits should be treated as retrieval candidates rather than confirmed molecular identities. The strict-label bridge in the latest-LSH layer was sparse, with 572 source-scan strict-label matches versus 197,920 rows without that bridge.

**Boundary.** These results support the claim that LMG1810 is a harder strict-retrieval domain. They do not show that LMG1810 lipids are absent from reference libraries, nor do they prove that AE1409 is biologically simpler. They establish the methodological problem addressed by the rest of the paper: exact retrieval is incomplete, especially in LMG1810, so structural-trait evidence must be recovered and governed separately from confirmed molecular identity.

## 3. Dual-branch retrieval expands lipid structural-trait evidence

**Question.** Because strict retrieval alone leaves a substantial candidate-trait gap, we asked whether a lipid-focused branch could expand class and double-bond evidence without replacing the strict retrieval layer.

**Design and data layer.** The combined strategy retained the active general branch as the strict spectral retrieval baseline and added a lipid-specific trait branch as an extension layer. The lipid branch was explicitly treated as candidate-trait evidence. It could contribute lipid class and double-bond hypotheses, but it could not upgrade an entry to confirmed molecular identity.

**Result.** The combined strategy increased query-level candidate availability to {v['AE1409_combined_avail']} in AE1409 and {v['LMG1810_combined_avail']} in LMG1810. The lipid branch added extension-only candidates for {v['AE1409_extension_gain']} of AE1409 queries and {v['LMG1810_extension_gain']} of LMG1810 queries. Combined threshold-pass rates were {v['AE1409_combined_threshold']} in AE1409 and {v['LMG1810_combined_threshold']} in LMG1810. The candidate evidence space also broadened: the combined output contained {v['AE1409_inchikeys']} unique candidate InChIKeys and {v['AE1409_lipid_classes']} lipid classes in AE1409, and {v['LMG1810_inchikeys']} unique candidate InChIKeys and {v['LMG1810_lipid_classes']} lipid classes in LMG1810. Combined double-bond evidence query rates were {v['AE1409_db_evidence']} and {v['LMG1810_db_evidence']}, respectively.

**Boundary.** The dual-branch strategy is therefore an evidence-expansion strategy, not an identity shortcut. The strict branch remains the identity-oriented retrieval baseline. The lipid branch contributes lipid structural-trait hypotheses, including class and double-bond evidence, that require downstream governance through parser correction, Q1 abundance anchoring, blank/decoy review and claim boundaries.

## 4. Q1 abundance anchoring supports a PE-driven unsaturation signal

**Question.** We then asked whether candidate lipid structural traits remained visible after anchoring them to blank-aware MS1 XIC relative abundance. This is the central scientific question of the manuscript: can an abundance-weighted structural-trait signal be recovered even when exact molecular retrieval is incomplete?

**Design and data layer.** Q1 used blank-aware MS1 XIC relative abundance anchoring. Candidate lipid traits were weighted by target blank-subtracted abundance rather than counted only as MS/MS candidate rows. The primary endpoint was the LMG1810 minus AE1409 deployment contrast in abundance-weighted mean double bonds. Unsaturation index was treated as a supporting metric. PUFA-chain-like fraction was retained as a secondary metric because earlier risk closure showed it could diverge from mean-DB behavior. Sensitivities included feature collapse, target-specific blank correction, Q2 class-normalization checks, decoy/blank review and PE-specific skeptical drops.

**Result.** Q1 supported a positive LMG1810 direction for abundance-weighted mean double bonds, with a deployment delta of +0.7215 and a 95% bootstrap interval from +0.2110 to +1.3374. The unsaturation index also remained positive (+0.0155). In contrast, the PUFA-chain-like fraction was negative (-0.2660), confirming that PUFA-chain-like behavior should be interpreted as a divergent secondary metric rather than as a duplicate of mean DB. Risk closure showed that the mean-DB signal was PE-driver dominated: removing PE eliminated the positive global direction, whereas removing top individual area or DB contributors did not fully explain the signal.

**Boundary.** Q1 is not Holm-style absolute quantification and does not confirm molecular abundance. It is a blank-aware, relative MS1 XIC abundance anchor for candidate structural traits. The result supports an LMG1810-higher abundance-anchored mean-DB/unsaturation signal, but the signal is PE-driver dominated rather than class-universal.

## 5. PE-driver closure and DreaMS high-DB consistency

**Question.** The PE-driven nature of Q1 created a narrow but important evidence-governance problem: are the high-driver PE candidates sufficiently supported as PE class and high-DB candidate traits, and does an independent learned MS/MS trait model agree with the high-DB interpretation?

**Design and data layer.** Seven PE high-driver candidates were reviewed as a targeted dossier rather than as confirmed molecular identifications. The review asked whether PE class, negative-mode [M-H]- adduct behavior, chain/DB-like fragments, XIC peak shape, blank risk and decoy risk were acceptable for main-text or supplement-level candidate evidence. In parallel, DreaMS was frozen as a non-release paper-class candidate-trait consistency layer. The DreaMS comparison asked whether the PE spectra looked high-DB-like in learned spectral-trait space, not whether DreaMS could identify the molecules or classify Q1 driver status.

**Result.** The PE dossier passed the targeted evidence checks: human decision pass 7/7, fatty-acyl support 7/7, headgroup support 5/7, XIC pass 7/7, blank fraction zero 7/7 and maximum target-specific decoy/target area ratio 0.003838. The AE1409 non-detection audit found no near m/z/RT Q1 same-adduct counterpart for the seven high-driver PE candidates. DreaMS negative-mode predictions agreed with the Q1 PE high-driver case set at the high-DB trait level and also indicated high-DB traits in matched LMG1810 PE non-driver controls.

**Boundary.** This is the key interpretive separation: DreaMS supports PE high-DB spectral-trait consistency, while Q1 abundance anchoring determines driver status. DreaMS does not confirm PE molecular identity, prove a PE mechanism, or distinguish high-driver PE candidates from all PE controls. The PE story remains PE-driver candidate-trait evidence supported by model-assisted governance and human review, not confirmed molecular mechanism.

## 6. Evidence governance prevents overclaiming

**Question.** Finally, we asked how to report a complex multi-layer workflow without converting candidate evidence into stronger claims than the data support.

**Design and data layer.** We froze a claim-evidence matrix, statistical closure table, figure plan, source/license summary, DreaMS model-scope table, public-only DreaMS benchmark, PE dossier summary and out-of-scope policy. DreaMS was explicitly kept as a non-release paper-class candidate-trait consistency layer. Positive-ion exact DB models, PA low-DB acquisition, Q1-v2 controlled expansion and locked-test opening were excluded from the writing-phase package.

**Result.** The governance layer clarifies which outputs can support main-text statements and which belong in supplement, diagnostic, weak-development or out-of-scope categories. Public-only DreaMS subsets supported caution rather than release claims: PE negative was usable as a public candidate-trait subset with performance caution, PG negative was promising but small, and PE/PC positive subsets were sanity checks only. Several paper-class faces, including GADG, DGTS/DGTA negative and DGCC negative, remained out-of-scope for exact DB prediction due to insufficient external experimental MS/MS evidence.

**Boundary.** The manuscript therefore does not claim complete lipid identification, release-grade AI annotation, absolute quantification or class-universal lipid remodeling. Its contribution is an auditable evidence-tiered workflow that recovers a PE-driven, abundance-anchored lipid unsaturation structural-trait signal under incomplete exact molecular retrieval.
"""


def build_methods_text() -> str:
    return """# Methods Skeleton v0.1

## 1. Dataset and latest-LSH representative spectra
Describe MTBLS2838, the AE1409 and LMG1810 deployments, and the latest-LSH representative MS/MS layer. State the 830,423 representative spectra and define the semantic layer as AI-usable query spectra rather than confirmed molecular annotations.

## 2. Spectrum linkage and final_with_ids MGF
Describe how stable spectrum identifiers, source metadata, scan-level linkage and MGF exports were generated. Emphasize auditability and reproducibility.

## 3. Strict retrieval baseline and reference-scale sensitivity
Describe the active general retrieval library v1.0, candidate generation, threshold-pass policy, target/decoy proxy, query-level rates and reference-scale sensitivity. State that strict retrieval outputs are candidates unless curated.

## 4. Dual-branch lipid candidate strategy
Describe the general branch and lipid-specific trait branch, their combination policy, extension-only candidates and evidence-tier separation. State that lipid-branch outputs expand candidate-trait evidence rather than confirmed identities.

## 5. Lipid trait parsing and parser correction
Describe parsing of lipid class, total carbon, total double bonds, chain-level PUFA-like traits and parser correction audits. Explain how missing or ambiguous DB labels were downgraded.

## 6. Q1 MS1 XIC abundance anchoring
Describe Q1 target selection, XIC extraction, target blank subtraction, relative abundance weighting and deployment-level contrast. Define Q1 as blank-aware MS1 XIC relative abundance anchoring, not absolute quantification.

## 7. Blank, decoy, feature-collapse and Q2 sensitivity
Describe blank fraction review, target-specific decoys, feature collapse, target-blank versus group-blank policies, Q2 class-normalization sensitivity and skeptical PE drop analyses.

## 8. PE-driver review and evidence closure
Describe the PE 7 high-driver dossier, human expert decision fields, fragment plausibility, headgroup/fatty-acyl support, XIC/RT review, blank/decoy review and AE1409 non-detection audit.

## 9. DreaMS inference and paper-class scope governance
Describe DreaMS only as a non-release paper-class candidate-trait consistency layer. Include model-selection policy, public-only benchmark caution, out-of-scope classes and the PE negative versus Q1 layer decomposition.

## 10. Statistical analysis and bootstrap confidence intervals
Describe deployment contrasts, sample/deployment bootstrap, fixed-effect sensitivities and the decision not to use mixed models as the primary claim engine in this manuscript.

## 11. Reproducibility manifests
Describe data, code, parameter, figure, source/license and claim-evidence manifests. List frozen outputs and superseded versions where relevant.
"""


def build_discussion_text() -> str:
    return """# Discussion Draft v0

The central result is that strict molecular retrieval was harder in the LMG1810 deployment, yet an evidence-tiered workflow still recovered a PE-driven abundance-anchored lipid unsaturation structural-trait signal. This is the key distinction of the study: incomplete exact-library retrieval did not erase the recoverable structural-trait signal, provided that retrieval, candidate lipid traits, MS1 abundance anchoring and AI consistency were kept as separate evidence layers.

Exact molecular identity is not the only scientifically useful endpoint in marine lipidomics. A strict library hit is valuable, but ecological or deployment-level signals may persist in class, chain and double-bond traits even when exact identification is incomplete. The workflow therefore treats strict retrieval as an identity-oriented candidate layer, lipid-focused retrieval as candidate-trait expansion, Q1 as blank-aware relative abundance anchoring and DreaMS as a learned spectral-trait consistency layer. This separation prevents candidate evidence from being silently promoted into confirmed identity.

The Q1 signal should be interpreted as PE-driver dominated rather than class-universal. The positive abundance-weighted mean-DB and unsaturation-index contrasts are compatible with a higher-unsaturation structural-trait signal in LMG1810, but PE-excluded sensitivity removes the global positive direction. The PE 7 dossier, fragment support, blank/decoy/XIC review and AE1409 non-detection audit support a PE-driver candidate-trait interpretation. They do not confirm a PE mechanism or establish full molecular identities.

DreaMS contributes useful but bounded evidence. In the PE negative Q1 case set, DreaMS agrees with the high-DB spectral-trait interpretation, including in matched LMG1810 PE non-driver controls. This supports structural-trait consistency, not driver specificity. Public-only benchmark results and paper-class scope governance also show why DreaMS was not released as a broad lipid annotation model and why positive-ion exact DB prediction was kept out of the main scientific claims.

The main limitations follow directly from the governance design. Candidate lipid traits are not confirmed molecular identities; Q1 is relative abundance anchoring rather than absolute quantification; DreaMS is not a release-grade annotation model; mixed models were not used as the primary claim engine; and several paper-class faces remain diagnostic, weak-development or out-of-scope. Future work should extend this framework to independent marine lipidomics datasets, standard-supported lipid classes, Q2/Q3 quantitative layers and separately validated trait-prediction models.
"""


def build_captions_text() -> str:
    return """# Figure Captions v0.1

## Figure 1. Evidence-tiered MS/MS lipid structural-trait workflow.
This schematic shows the analysis as a governed evidence system rather than a single lipid-identification engine. The workflow begins with 830,423 latest-LSH representative MS/MS spectra, then separates strict retrieval, lipid candidate-trait expansion, Q1 MS1 abundance anchoring, PE-driver closure, DreaMS candidate-trait consistency and claim governance. Boundary: identity, trait, abundance and AI consistency are distinct evidence layers; candidate evidence is not confirmed molecular identity.

## Figure 2. LMG1810 is a harder strict-retrieval domain.
This figure tests whether LMG1810 is harder for strict molecular retrieval than AE1409. Panel A compares active-general target threshold pass rates with a mass-shift decoy proxy. Panel B shows that broad candidate generation can coexist with lower strict threshold pass rates. Panel C shows the sparse source-scan strict-label bridge in the latest-LSH layer. Panel D states the interpretation boundary. Conclusion: LMG1810 has lower strict threshold retrieval, but retrieval harder does not mean scientific signal absent. Boundary: strict retrieval hits are candidate evidence, not confirmed identities.

## Figure 3. A lipid-focused branch expands candidate-trait evidence without replacing strict retrieval.
This figure asks why a dual-branch strategy was needed. Panel A compares query-level candidate availability across the general branch, lipid trait branch and combined strategy. Panel B shows extension-only gain and combined double-bond evidence rates. Panel C summarizes candidate evidence-space expansion by lipid classes, unique candidate InChIKeys and DB evidence rows. Panel D maps the evidence tiers. Conclusion: the lipid branch expands candidate lipid structural-trait evidence. Boundary: lipid-branch and extension-only outputs remain candidate-trait evidence, not confirmed molecular identity.

## Figure 4. Q1 abundance anchoring supports a PE-driven unsaturation signal.
This figure summarizes the Q1 blank-aware MS1 XIC relative abundance anchoring result. It reports the LMG1810 minus AE1409 deployment contrast for abundance-weighted mean double bonds, unsaturation index and PUFA-chain-like fraction, together with hardening sensitivities. Conclusion: mean DB and unsaturation index support an LMG1810-positive direction, while PUFA-chain-like fraction diverges as a secondary metric. Boundary: Q1 is relative abundance anchoring, not absolute quantification.

## Figure 5. PE-driver evidence closure.
This figure summarizes the targeted PE 7 high-driver evidence closure. It combines manual decision status, fatty-acyl and headgroup support, XIC/blank/decoy review, skeptical PE sensitivity and AE1409 non-detection. Conclusion: the Q1 mean-DB signal is PE-driver dominated and supported by PE candidate-trait governance. Boundary: the PE 7 dossier supports PE-driven candidate evidence, not confirmed PE molecular identities or a confirmed PE mechanism.

## Figure 6. DreaMS supports PE high-DB spectral-trait consistency under scope governance.
This figure positions DreaMS as a non-release paper-class candidate-trait consistency layer. It decomposes Q1 PE high-driver status into DreaMS spectral trait, candidate annotation trait and Q1 abundance contribution, and places public-only benchmark performance in scope. Conclusion: DreaMS supports high-DB PE spectral-trait consistency in the Q1 case set and matched PE controls. Boundary: Q1 abundance anchoring determines driver status; DreaMS does not confirm identity, prove mechanism or provide a release-grade annotation model.
"""


def build_title_options() -> str:
    return """# Title Options v0.1

## Recommended working title
Evidence-tiered MS/MS lipidomics recovers a PE-driven unsaturation trait signal beyond exact molecular retrieval

## Alternatives
Abundance-anchored MS/MS structural traits reveal a PE-driven lipid unsaturation signal in cold-water marine samples

An AI-governed evidence-tiered MS/MS workflow recovers lipid unsaturation traits beyond exact molecular retrieval
"""


def build_report(output_dir: Path, figure2: list[Path], figure3: list[Path]) -> str:
    return f"""# Manuscript v0.1 Assembly Report

Generated at: {datetime.now(timezone.utc).isoformat()}

## Status

This is a manuscript-writing package, not a new experiment package.

- New experiments run: no
- DreaMS training: no
- Locked test opened: no
- Q1-v2 expansion: no
- Positive-ion exact DB release: no
- Mixed model promoted to primary claim engine: no

## New in v0.1

- Added Figure 2 strict-retrieval harder bridge figure.
- Added Figure 3 dual-branch candidate-trait evidence bridge figure.
- Expanded Results from v0 into a six-section v0.1 draft with question/design/result/boundary structure.
- Added Methods skeleton with 11 sections.
- Added Discussion v0.
- Updated Figure 1-6 captions to include question, data layer, conclusion and boundary.

## New figure files

- {figure2[0]}
- {figure2[1]}
- {figure3[0]}
- {figure3[1]}

## Core manuscript line

Retrieval harder, trait signal recoverable, PE-driven, evidence-governed.

## Boundary

Candidate evidence remains candidate evidence. Q1 is not absolute quantification. DreaMS is a non-release candidate-trait consistency layer. PE-driver dominance is an abundance-anchored candidate-trait result, not confirmed PE mechanism.
"""


def copy_supporting_tables(out_dir: Path) -> list[Path]:
    copied: list[Path] = []
    pairs = [
        (FREEZE / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv", out_dir / "supporting" / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv"),
        (FREEZE / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md", out_dir / "supporting" / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md"),
        (DREAMS / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv", out_dir / "supporting" / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv"),
        (DREAMS / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv", out_dir / "supporting" / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv"),
        (DREAMS / "DREAMS_PAPER_CLASS_MODEL_SELECTION_POLICY_V1.md", out_dir / "supporting" / "DREAMS_PAPER_CLASS_MODEL_SELECTION_POLICY_V1.md"),
        (V0 / "SUPPLEMENTARY_TABLES_READY_INDEX_V0.tsv", out_dir / "SUPPLEMENTARY_TABLES_READY_INDEX_V0_1.tsv"),
    ]
    for src, dst in pairs:
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(dst)
    return copied


def build_figure_status(output_dir: Path) -> list[dict[str, str]]:
    rows = [
        {
            "figure": "Figure 1",
            "status": "copied_from_v0",
            "png": str(output_dir / "figures" / "Figure_1_evidence_tiered_workflow_v0.png"),
            "pdf": str(output_dir / "figures" / "Figure_1_evidence_tiered_workflow_v0.pdf"),
            "role": "workflow entry figure",
        },
        {
            "figure": "Figure 2",
            "status": "generated_v0_1",
            "png": str(output_dir / "figures" / "Figure_2_strict_retrieval_harder_v0_1.png"),
            "pdf": str(output_dir / "figures" / "Figure_2_strict_retrieval_harder_v0_1.pdf"),
            "role": "strict retrieval harder bridge",
        },
        {
            "figure": "Figure 3",
            "status": "generated_v0_1",
            "png": str(output_dir / "figures" / "Figure_3_dual_branch_candidate_trait_evidence_v0_1.png"),
            "pdf": str(output_dir / "figures" / "Figure_3_dual_branch_candidate_trait_evidence_v0_1.pdf"),
            "role": "dual branch candidate-trait bridge",
        },
        {
            "figure": "Figure 4",
            "status": "copied_from_v0",
            "png": str(output_dir / "figures" / "Figure_4_Q1_abundance_anchoring_v0.png"),
            "pdf": str(output_dir / "figures" / "Figure_4_Q1_abundance_anchoring_v0.pdf"),
            "role": "core Q1 abundance anchoring result",
        },
        {
            "figure": "Figure 5",
            "status": "copied_from_v0",
            "png": str(output_dir / "figures" / "Figure_5_PE_driver_closure_v0.png"),
            "pdf": str(output_dir / "figures" / "Figure_5_PE_driver_closure_v0.pdf"),
            "role": "PE-driver evidence closure",
        },
        {
            "figure": "Figure 6",
            "status": "copied_from_dreams_freeze",
            "png": str(output_dir / "figures" / "Figure_6_PE_Q1_DreaMS_layer_decomposition_v0.png"),
            "pdf": str(output_dir / "figures" / "Figure_6_PE_Q1_DreaMS_layer_decomposition_v0.pdf"),
            "role": "DreaMS candidate-trait consistency layer",
        },
    ]
    return rows


def write_manifest(output_dir: Path, outputs: list[Path], values: dict[str, str]) -> None:
    manifest = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "phase": "manuscript_v0_1_assembly",
        "output_dir": str(output_dir),
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion_started": False,
        "positive_ion_exact_db_release": False,
        "core_line": "retrieval harder, trait signal recoverable, PE-driven, evidence-governed",
        "source_tables": {
            "combined_branch_summary": str(ACTIVE_COMBINED / "combined_branch_summary.tsv"),
            "combined_candidate_strategy_summary": str(ACTIVE_COMBINED / "combined_candidate_strategy_summary.tsv"),
            "mass_shift_decoy_calibration_summary": str(ACTIVE_DECOY / "mass_shift_decoy_calibration_summary.tsv"),
            "latest_lsh_strict_label_projection_summary": str(ACTIVE_COMBINED / "hardening" / "latest_lsh_strict_label_projection_summary.tsv"),
        },
        "key_values": values,
        "outputs": [
            {"path": str(path), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in sorted(set(outputs), key=lambda p: str(p).lower())
            if path.exists() and path.is_file()
        ],
    }
    write_text(output_dir / "MANUSCRIPT_V0_1_MANIFEST.json", json.dumps(manifest, indent=2, ensure_ascii=False))


def mirror_output(output_dir: Path, knowledge_dir: Path) -> None:
    knowledge_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(output_dir, knowledge_dir, dirs_exist_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--knowledge-output", type=Path, default=KNOWLEDGE_OUT)
    args = parser.parse_args()

    output_dir = args.output
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "figures").mkdir(parents=True, exist_ok=True)

    branch = read_tsv(ACTIVE_COMBINED / "combined_branch_summary.tsv")
    strategy = read_tsv(ACTIVE_COMBINED / "combined_candidate_strategy_summary.tsv")
    decoy = read_tsv(ACTIVE_DECOY / "mass_shift_decoy_calibration_summary.tsv")
    strict_projection = read_tsv(ACTIVE_COMBINED / "hardening" / "latest_lsh_strict_label_projection_summary.tsv")
    values = build_values(branch, strategy, decoy)

    copied_figures = copy_existing_figures(output_dir)
    figure2 = draw_figure2(output_dir, branch, strategy, decoy, strict_projection)
    figure3 = draw_figure3(output_dir, branch, strategy)

    text_outputs: list[Path] = []
    results_path = output_dir / "RESULTS_DRAFT_V0_1.md"
    methods_path = output_dir / "METHODS_SKELETON_V0_1.md"
    discussion_path = output_dir / "DISCUSSION_DRAFT_V0.md"
    captions_path = output_dir / "FIGURE_CAPTIONS_V0_1.md"
    titles_path = output_dir / "TITLE_OPTIONS_V0_1.md"
    manuscript_path = output_dir / "MANUSCRIPT_V0_1_DRAFT.md"
    report_path = output_dir / "MANUSCRIPT_V0_1_ASSEMBLY_REPORT.md"

    results = build_results_text(values)
    methods = build_methods_text()
    discussion = build_discussion_text()
    captions = build_captions_text()
    titles = build_title_options()
    manuscript = "\n\n".join(
        [
            titles,
            "# Manuscript v0.1 Draft\n\nWorking status: writing-phase draft assembled from frozen evidence. No new experiments, model training or locked-test use.\n",
            results,
            methods,
            discussion,
        ]
    )
    report = build_report(output_dir, figure2, figure3)

    for path, text in [
        (results_path, results),
        (methods_path, methods),
        (discussion_path, discussion),
        (captions_path, captions),
        (titles_path, titles),
        (manuscript_path, manuscript),
        (report_path, report),
    ]:
        write_text(path, text)
        text_outputs.append(path)

    figure_status = build_figure_status(output_dir)
    figure_status_path = output_dir / "FIGURE_STATUS_V0_1.tsv"
    write_tsv(figure_status_path, figure_status)
    support = copy_supporting_tables(output_dir)

    outputs = copied_figures + figure2 + figure3 + text_outputs + [figure_status_path] + support
    write_manifest(output_dir, outputs, values)
    outputs.append(output_dir / "MANUSCRIPT_V0_1_MANIFEST.json")

    mirror_output(output_dir, args.knowledge_output)

    print(json.dumps({"output_dir": str(output_dir), "knowledge_output": str(args.knowledge_output), "outputs": len(outputs)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
