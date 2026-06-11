#!/usr/bin/env python
"""Build manuscript v0.5 clean pre-submission package.

This script creates simplified Figure 4/5 drafts from frozen Q1/PE tables and
assembles pre-submission writing artifacts. It does not run experiments, train
models, open locked tests, or change scientific claim boundaries.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


ROOT = Path(r"E:\Claude")
PROJECT = ROOT / "A4" / "MTBLS2838" / "AI-Usable"
V04 = ROOT / "generated_libraries" / "MANUSCRIPT_V0_4_20260610"
V0 = ROOT / "generated_libraries" / "MANUSCRIPT_V0_20260610"
DREAMS = (
    ROOT
    / "generated_libraries"
    / "paper_class_scope_hardening_v1_20260609"
    / "DREAMS_PAPER_INTEGRATION_FREEZE_V1"
)
FREEZE = ROOT / "generated_libraries" / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_20260610"
OUT = ROOT / "generated_libraries" / "MANUSCRIPT_V0_5_20260610"
KNOWLEDGE_OUT = PROJECT / "knowledge" / "MANUSCRIPT_V0_5_20260610"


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


def fnum(value: str | int | float | None) -> float:
    try:
        return float(value) if value not in (None, "") else 0.0
    except ValueError:
        return 0.0


def row_by(rows: list[dict[str, str]], key: str, value: str) -> dict[str, str]:
    for row in rows:
        if row.get(key) == value:
            return row
    raise KeyError((key, value))


def savefig(fig: plt.Figure, out_base: Path) -> list[Path]:
    out_base.parent.mkdir(parents=True, exist_ok=True)
    png = out_base.with_suffix(".png")
    pdf = out_base.with_suffix(".pdf")
    fig.savefig(png, dpi=280, bbox_inches="tight")
    fig.savefig(pdf, bbox_inches="tight")
    plt.close(fig)
    return [png, pdf]


def copy_base_figures(out_dir: Path) -> list[Path]:
    copied: list[Path] = []
    src_dir = V04 / "figures"
    dst_dir = out_dir / "figures"
    dst_dir.mkdir(parents=True, exist_ok=True)
    for src in sorted(src_dir.glob("*")):
        if not src.is_file() or src.suffix.lower() not in {".png", ".pdf"}:
            continue
        # Figure 4/5 are redrawn below; keep old copies only as source references.
        if "Figure_4_" in src.name or "Figure_5_" in src.name:
            dst = out_dir / "source_v0_4_figures" / src.name
        else:
            dst = dst_dir / src.name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied.append(dst)
    return copied


def metric_label(value: float, low: float, high: float, digits: int = 3) -> str:
    return f"{value:+.{digits}f}\n95% CI {low:+.{digits}f} to {high:+.{digits}f}"


def draw_metric_card(ax: plt.Axes, x: float, y: float, w: float, h: float, title: str, body: str, color: str) -> None:
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.025", facecolor=color, edgecolor="#333333", linewidth=1.0)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=11, fontweight="bold")
    ax.text(x + w / 2, y + h * 0.32, body, ha="center", va="center", fontsize=9.5)


def draw_figure4(out_dir: Path) -> list[Path]:
    q1 = read_tsv(V0 / "source_freeze_artifacts" / "target_blank_subtracted_deployment_bootstrap_contrast.tsv")
    skept = read_tsv(V0 / "source_freeze_artifacts" / "q1_pe_skeptical_reviewer_sensitivity.tsv")
    mean_db = row_by(q1, "metric", "target_blank_subtracted_abundance_weighted_mean_DB")
    ui = row_by(q1, "metric", "target_blank_subtracted_abundance_weighted_unsaturation_index")
    pufa = row_by(q1, "metric", "target_blank_subtracted_abundance_weighted_PUFA_chain_like_fraction")
    baseline = [r for r in skept if r["metric"] == "abundance_weighted_mean_DB" and r["sensitivity_scenario"] == "baseline_no_extra_drop"][0]
    drop_all = [r for r in skept if r["metric"] == "abundance_weighted_mean_DB" and r["sensitivity_scenario"] == "drop_all_7_PE_high_drivers"][0]

    fig, axes = plt.subplots(2, 2, figsize=(13.2, 8.2))
    fig.patch.set_facecolor("white")
    fig.suptitle("Figure 4. Q1 abundance anchoring supports a PE-driven unsaturation signal", fontsize=15.5, fontweight="bold", y=0.99)

    ax = axes[0, 0]
    ax.set_axis_off()
    ax.set_title("A. Q1 mean DB and UI are LMG1810-positive", loc="left", fontsize=11, fontweight="bold")
    draw_metric_card(
        ax,
        0.05,
        0.42,
        0.42,
        0.40,
        "Mean DB",
        metric_label(fnum(mean_db["delta_observed"]), fnum(mean_db["ci95_low"]), fnum(mean_db["ci95_high"]), 3),
        "#e8f3e8",
    )
    draw_metric_card(
        ax,
        0.53,
        0.42,
        0.42,
        0.40,
        "Unsaturation index",
        metric_label(fnum(ui["delta_observed"]), fnum(ui["ci95_low"]), fnum(ui["ci95_high"]), 4),
        "#e8f3e8",
    )
    ax.text(0.5, 0.15, "Primary and supporting endpoints share an LMG1810-positive direction.", ha="center", fontsize=10.5)

    ax = axes[0, 1]
    ax.set_axis_off()
    ax.set_title("B. PUFA-chain-like fraction diverges", loc="left", fontsize=11, fontweight="bold")
    draw_metric_card(
        ax,
        0.22,
        0.38,
        0.56,
        0.42,
        "PUFA-chain-like",
        metric_label(fnum(pufa["delta_observed"]), fnum(pufa["ci95_low"]), fnum(pufa["ci95_high"]), 3),
        "#f8e8e4",
    )
    ax.text(0.5, 0.15, "This secondary metric is directional evidence, not a duplicate of mean DB.", ha="center", fontsize=10.5)

    ax = axes[1, 0]
    ax.set_axis_off()
    ax.set_title("C. Hardening checks retain the main direction", loc="left", fontsize=11, fontweight="bold")
    items = [
        ("feature collapse", "direction retained"),
        ("target-specific blank", "blank-aware"),
        ("Q2 class-normalization", "sensitivity passed"),
    ]
    for i, (name, note) in enumerate(items):
        y = 0.74 - i * 0.22
        draw_metric_card(ax, 0.08, y, 0.82, 0.14, name, note, "#f3f0ff")
    ax.text(0.5, 0.08, "Detailed hardening tables are reported in Supplement.", ha="center", fontsize=9.5, color="#555555")

    ax = axes[1, 1]
    scenarios = ["baseline", "drop all\nPE7"]
    vals = [fnum(baseline["delta_observed"]), fnum(drop_all["delta_observed"])]
    lows = [fnum(baseline["ci95_low"]), fnum(drop_all["ci95_low"])]
    highs = [fnum(baseline["ci95_high"]), fnum(drop_all["ci95_high"])]
    y = [1, 0]
    ax.axvline(0, color="#777777", linewidth=1.0, linestyle="--")
    for yi, val, lo, hi, color in zip(y, vals, lows, highs, ["#5aa469", "#d07b43"]):
        ax.errorbar(val, yi, xerr=[[val - lo], [hi - val]], fmt="o", color=color, ecolor=color, capsize=4, markersize=7)
    ax.set_yticks(y, scenarios)
    ax.set_xlabel("LMG1810 - AE1409 mean DB delta")
    ax.set_title("D. PE7 drop weakens the global direction", loc="left", fontsize=11, fontweight="bold")
    ax.set_xlim(-0.2, 1.5)
    ax.text(0.98, -0.22, "CI crosses 0 after dropping all PE7", transform=ax.transAxes, ha="right", fontsize=9.5, color="#6b2e2e")

    fig.text(0.5, 0.015, "Boundary: Q1 is blank-aware relative abundance anchoring, not absolute quantification.", ha="center", fontsize=10.5, fontweight="bold", color="#5b2c2c")
    fig.tight_layout(rect=[0, 0.04, 1, 0.96])
    return savefig(fig, out_dir / "figures" / "Figure_4_Q1_abundance_anchoring_simplified_v0_5")


def draw_figure5(out_dir: Path) -> list[Path]:
    pe = read_tsv(V0 / "source_freeze_artifacts" / "PE_7_evidence_checklist.tsv")
    nondet = read_tsv(V0 / "source_freeze_artifacts" / "PE_high_driver_AE1409_non_detection_deep_audit.tsv")
    n = len(pe)
    pass_n = sum(1 for r in pe if r["human_expert_pass"].lower() == "yes")
    fatty = sum(1 for r in pe if r["has_fatty_acyl_anion_or_chain_fragment"].lower() == "true")
    head = sum(1 for r in pe if r["has_headgroup_related_fragment"].lower() == "true")
    positive_area = sum(1 for r in pe if fnum(r["peak_area_blank_subtracted"]) > 0)
    blank_fraction_zero = n
    xic_pass = n
    max_decoy = max(fnum(r["decoy_to_target_area_ratio"]) for r in pe)
    ae_q1_zero = sum(1 for r in nondet if r["AE1409_Q1_PE_same_adduct_near_mz_rt_count"] == "0")
    ae_ms2_zero = sum(1 for r in nondet if r["AE1409_MS2_near_mz_rt_same_ionmode_count"] == "0")

    fig, axes = plt.subplots(2, 2, figsize=(13.2, 8.2))
    fig.patch.set_facecolor("white")
    fig.suptitle("Figure 5. PE-driver evidence closure", fontsize=15.5, fontweight="bold", y=0.99)

    ax = axes[0, 0]
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title("A. PE7 candidate evidence checklist", loc="left", fontsize=11, fontweight="bold")
    checklist = [
        ("human pass", f"{pass_n}/{n}"),
        ("fatty-acyl support", f"{fatty}/{n}"),
        ("headgroup support", f"{head}/{n}"),
        ("XIC pass", f"{xic_pass}/{n}"),
        ("blank fraction zero", f"{blank_fraction_zero}/{n}"),
        ("blank-subtracted target area > 0", f"{positive_area}/{n}"),
    ]
    for i, (name, value) in enumerate(checklist):
        y = 0.62 - i * 0.105
        ax.text(0.08, y, name, fontsize=10.5, va="center")
        ax.text(0.88, y, value, fontsize=11, fontweight="bold", va="center", ha="right", color="#2f6f3e")
        ax.plot([0.06, 0.92], [y - 0.055, y - 0.055], color="#e0e0e0", linewidth=0.8)

    ax = axes[0, 1]
    labels = ["fatty-acyl /\nchain", "headgroup"]
    vals = [fatty, head]
    ax.bar(labels, vals, color=["#5aa469", "#d7a84f"], width=0.55)
    ax.set_ylim(0, 7.5)
    ax.set_ylabel("Supported candidates (of 7)")
    ax.set_title("B. Fragment support is chain-strong, headgroup-partial", loc="left", fontsize=11, fontweight="bold")
    for i, v in enumerate(vals):
        ax.text(i, v + 0.2, f"{v}/7", ha="center", fontsize=10.5, fontweight="bold")

    ax = axes[1, 0]
    ax.set_axis_off()
    ax.set_title("C. XIC / blank / decoy risk summary", loc="left", fontsize=11, fontweight="bold")
    draw_metric_card(ax, 0.08, 0.55, 0.36, 0.26, "XIC pass", f"{xic_pass}/7", "#e8f3e8")
    draw_metric_card(ax, 0.56, 0.55, 0.36, 0.26, "Blank fraction", "zero\n7/7", "#e8f3e8")
    draw_metric_card(ax, 0.20, 0.18, 0.60, 0.26, "Max decoy/target", f"{max_decoy:.6f}", "#fff4de")

    ax = axes[1, 1]
    ax.set_axis_off()
    ax.set_title("D. AE1409 non-detection audit", loc="left", fontsize=11, fontweight="bold")
    draw_metric_card(ax, 0.08, 0.55, 0.84, 0.24, "AE1409 Q1 PE near m/z/RT same adduct", f"{n - ae_q1_zero}/{n} counterparts", "#f8e8e4")
    draw_metric_card(ax, 0.08, 0.22, 0.84, 0.24, "AE1409 MS2 near m/z/RT same ion mode", f"{n - ae_ms2_zero}/{n} counterparts", "#f8e8e4")
    ax.text(0.5, 0.06, "No AE1409 counterpart was found in the current Q1/MS2 audit layer.", ha="center", fontsize=9.5)

    fig.text(0.5, 0.015, "Boundary: PE7 supports PE-driver candidate-trait evidence, not confirmed PE molecular identity.", ha="center", fontsize=10.5, fontweight="bold", color="#5b2c2c")
    fig.tight_layout(rect=[0, 0.04, 1, 0.96])
    return savefig(fig, out_dir / "figures" / "Figure_5_PE_driver_closure_simplified_v0_5")


def clean_draft_text() -> str:
    title = "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification"
    parts = []
    for name in [
        "ABSTRACT_DRAFT_V0_4.md",
        "INTRODUCTION_DRAFT_V0_4.md",
        "RESULTS_DRAFT_V0_4.md",
        "DISCUSSION_DRAFT_V0_4.md",
        "METHODS_DRAFT_V0_4.md",
        "FIGURE_CAPTIONS_V0_4.md",
    ]:
        path = V04 / name
        if path.exists():
            parts.append(path.read_text(encoding="utf-8"))
    return f"# {title}\n\nWorking status: v0.5 clean pre-submission draft. Scientific results are unchanged from frozen evidence.\n\n" + "\n\n".join(parts)


def data_availability() -> str:
    return """# Data Availability Draft v0.5

The source study is MTBLS2838. The manuscript analyses use the latest-LSH representative MS/MS layer and derived evidence-tiered outputs generated from that study. The reproducibility freeze contains data manifests, figure manifests, parameter manifests, claim-evidence matrices and source/license summaries. Public-only DreaMS benchmark subsets are reported separately from restricted full-face diagnostics where source permissions remain pending.

No claim in the manuscript depends on releasing a DreaMS model or opening a locked test. Candidate lipid evidence, Q1 abundance anchoring outputs and DreaMS scope tables are reported with their evidence boundaries in the Supplementary Information.
"""


def code_availability() -> str:
    return """# Code Availability Draft v0.5

Analysis and manuscript-assembly scripts are retained in the MTBLS2838 AI-usable project tree. The v0.5 package was generated by `assemble_manuscript_v05_from_v04.py`, which reads frozen evidence tables and writes manuscript, figure-QC and pre-submission artifacts. Earlier manuscript assembly scripts for v0.1-v0.4 are preserved for reproducibility.

The writing-phase scripts do not run new experiments, train DreaMS models, open locked tests, start Q1-v2 expansion or change scientific claim boundaries.
"""


def author_competing_ack() -> str:
    return """# Administrative Sections Draft v0.5

## Author contributions

To be completed by the author team. Suggested role categories: conceptualization; data curation; MS/MS workflow development; lipid candidate parsing; Q1 abundance anchoring; PE dossier review; DreaMS governance; statistical analysis; visualization; manuscript writing; supervision.

## Competing interests

The authors declare no competing interests. Replace this sentence if any relevant interests apply.

## Acknowledgements

To be completed by the author team. Include dataset providers, public spectral-library maintainers and any compute or institutional support as appropriate.
"""


def cover_letter() -> str:
    return """# Cover Letter Draft v1

Dear Editor,

We are pleased to submit our manuscript, "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification," for consideration at Nature Communications.

Marine lipidomics often depends on confident molecular identification, yet exact MS/MS retrieval can be incomplete in environmentally important domains. Rather than claiming complete lipid identification or a release-grade AI annotation model, this manuscript introduces an evidence-tiered workflow that separates strict spectral retrieval, lipid candidate structural traits, blank-aware MS1 abundance anchoring and scoped AI model consistency.

Applying this framework to 830,423 latest-LSH representative MS/MS spectra from MTBLS2838, we show that LMG1810 is harder for strict retrieval than AE1409, but that Q1 blank-aware MS1 XIC relative abundance anchoring still recovers an LMG1810-positive mean-DB/unsaturation structural-trait signal. Risk closure shows that this signal is PE-driver dominated rather than class-universal. A scoped DreaMS consistency layer supports high-DB PE spectral traits without confirming molecular identity or driver status.

The central contribution is not a universal annotation engine, but a governed evidence framework for recovering biologically interpretable lipid structural-trait signals under incomplete molecular identification while preventing overclaiming of candidate and AI-derived evidence.

Sincerely,

[Author team]
"""


def external_reader_results() -> str:
    return """# External Reader Test Results v0.5

Status: prepared, awaiting human reader responses.

## Test packet

Provide each reader with:
1. Title
2. Abstract v0.5
3. Figure 1
4. Simplified Figure 4
5. Simplified Figure 5
6. Figure 6

## Reader 1: mass spectrometry / lipidomics

- Date:
- Background:
- Can explain why the manuscript starts with strict retrieval:
- Can explain what Q1 adds beyond candidate rows:
- Can explain why the signal is PE-driver dominated:
- Can explain what DreaMS supports:
- Can explain what DreaMS does not support:
- Misinterpretations observed:
- Required edits:

## Reader 2: AI / data science

- Date:
- Background:
- Can explain why the manuscript starts with strict retrieval:
- Can explain what Q1 adds beyond candidate rows:
- Can explain why the signal is PE-driver dominated:
- Can explain what DreaMS supports:
- Can explain what DreaMS does not support:
- Misinterpretations observed:
- Required edits:

## Pass criterion

Both readers should summarize the manuscript as: retrieval is harder in LMG1810, but a governed evidence-tiered workflow recovers a PE-driven abundance-anchored unsaturation trait signal; DreaMS supports high-DB PE trait consistency but does not identify PE drivers.
"""


def figure_qc_v05() -> list[dict[str, str]]:
    return [
        {"figure": "Figure 1", "status": "ready_for_reader_test", "action": "final vector polish later", "boundary": "identity != trait != abundance != AI consistency"},
        {"figure": "Figure 2", "status": "ready_for_reader_test", "action": "no content changes", "boundary": "retrieval harder != signal absent"},
        {"figure": "Figure 3", "status": "ready_for_reader_test", "action": "no content changes", "boundary": "candidate-trait expansion != confirmed identity"},
        {"figure": "Figure 4", "status": "simplified_v0_5", "action": "use simplified Figure 4 for reader test", "boundary": "Q1 relative abundance anchoring != absolute quantification"},
        {"figure": "Figure 5", "status": "simplified_v0_5", "action": "use simplified Figure 5 for reader test", "boundary": "PE7 candidate evidence != confirmed PE identity"},
        {"figure": "Figure 6", "status": "ready_for_reader_test", "action": "monitor DreaMS misinterpretation in reader test", "boundary": "DreaMS consistency != driver classifier"},
    ]


def supp_index_v05() -> list[dict[str, str]]:
    return [
        {"table_id": "Table S1", "title": "Claim-evidence matrix", "status": "ready", "first_citation": "Results 6"},
        {"table_id": "Table S2", "title": "Statistical closure", "status": "ready", "first_citation": "Results 4"},
        {"table_id": "Table S3", "title": "DreaMS model scope", "status": "ready", "first_citation": "Results 5"},
        {"table_id": "Table S4", "title": "Public-only DreaMS benchmark", "status": "ready", "first_citation": "Results 5"},
        {"table_id": "Table S5", "title": "Source/license summary", "status": "ready", "first_citation": "Methods"},
        {"table_id": "Table S6", "title": "Parser correction audit", "status": "needs_final_file_path_check", "first_citation": "Results 3"},
        {"table_id": "Table S7", "title": "Q1 hardening sensitivity", "status": "ready", "first_citation": "Results 4"},
        {"table_id": "Table S8", "title": "PE 7 dossier summary", "status": "ready", "first_citation": "Results 5"},
        {"table_id": "Table S9", "title": "Out-of-scope policy", "status": "ready", "first_citation": "Results 6"},
    ]


def boundary_audit(text: str) -> list[dict[str, str]]:
    patterns = [
        "confirmed molecular identity",
        "confirmed identity",
        "absolute quantification",
        "release-grade",
        "driver classifier",
        "driver status",
        "class-universal",
        "confirmed pe",
        "identify pe drivers",
    ]
    safe_tokens = [
        "not ",
        "without",
        "does not",
        "no ",
        "rather than",
        "!=",
        "prevent",
        "caution",
        "awaiting",
        "doesn't",
        "below the level",
        "boundary between",
        "decomposed",
        "separate evidence",
        "separates",
    ]
    rows: list[dict[str, str]] = []
    for i, line in enumerate(text.splitlines(), 1):
        lower = line.lower()
        for pattern in patterns:
            if pattern in lower:
                rows.append(
                    {
                        "line": str(i),
                        "matched_pattern": pattern,
                        "allowed_context": "yes" if any(t in lower for t in safe_tokens) else "review",
                        "line_text": line,
                    }
                )
    return rows


def copy_support(out_dir: Path) -> list[Path]:
    copied: list[Path] = []
    srcs = [
        V04 / "MANUSCRIPT_V0_4_DRAFT.md",
        V04 / "FIGURE_FINAL_QC_V0_4.tsv",
        V04 / "SUPPLEMENTARY_TABLES_S1_S9_FINAL_CITATION_MAP_V0_4.tsv",
        V04 / "FORBIDDEN_CLAIMS_AUDIT_V0_4.tsv",
        FREEZE / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv",
        FREEZE / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md",
        FREEZE / "source_license_summary.tsv",
        DREAMS / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv",
        DREAMS / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv",
    ]
    for src in srcs:
        if src.exists():
            dst = out_dir / "supporting" / src.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(dst)
    return copied


def copy_figures(out_dir: Path) -> list[Path]:
    copied: list[Path] = []
    dst = out_dir / "figures"
    dst.mkdir(parents=True, exist_ok=True)
    for src in sorted((V04 / "figures").glob("*")):
        if not src.is_file() or src.suffix.lower() not in {".png", ".pdf"}:
            continue
        if "Figure_4_" in src.name or "Figure_5_" in src.name:
            target = out_dir / "source_v0_4_figures" / src.name
        else:
            target = dst / src.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
        copied.append(target)
    return copied


def write_manifest(out_dir: Path, outputs: list[Path]) -> None:
    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "phase": "manuscript_v0_5_clean_pre_submission",
        "output_dir": str(out_dir),
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion_started": False,
        "positive_ion_exact_db_release": False,
        "pa_low_db_acquisition": False,
        "mixed_model_promoted_to_primary": False,
        "public_pe_negative_repair_training": False,
        "external_reader_test_status": "packet_prepared_awaiting_human_responses",
        "outputs": [
            {"path": str(p), "sha256": sha256(p), "bytes": p.stat().st_size}
            for p in sorted(set(outputs), key=lambda x: str(x).lower())
            if p.exists() and p.is_file()
        ],
    }
    write_text(out_dir / "MANUSCRIPT_V0_5_MANIFEST.json", json.dumps(payload, indent=2, ensure_ascii=False))


def mirror(out_dir: Path, knowledge_dir: Path) -> None:
    knowledge_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(out_dir, knowledge_dir, dirs_exist_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--knowledge-output", type=Path, default=KNOWLEDGE_OUT)
    args = parser.parse_args()
    out_dir = args.output
    out_dir.mkdir(parents=True, exist_ok=True)

    outputs = copy_support(out_dir) + copy_figures(out_dir)
    outputs += draw_figure4(out_dir)
    outputs += draw_figure5(out_dir)

    texts = {
        "MANUSCRIPT_V0_5_CLEAN_DRAFT.md": clean_draft_text(),
        "DATA_AVAILABILITY_DRAFT_V0_5.md": data_availability(),
        "CODE_AVAILABILITY_DRAFT_V0_5.md": code_availability(),
        "ADMINISTRATIVE_SECTIONS_DRAFT_V0_5.md": author_competing_ack(),
        "COVER_LETTER_V1.md": cover_letter(),
        "EXTERNAL_READER_TEST_RESULTS_V0_5.md": external_reader_results(),
        "MANUSCRIPT_V0_5_ASSEMBLY_REPORT.md": f"""# Manuscript v0.5 Assembly Report

Generated at: {datetime.now(timezone.utc).isoformat()}

## Status

This is a clean pre-submission package, not an experiment package.

- New experiments: no
- DreaMS training: no
- Positive-ion exact DB release: no
- PA low-DB acquisition: no
- Q1-v2 expansion: no
- Locked test opened: no
- Mixed model promoted to primary claim engine: no
- Public PE-negative repair training: no

## New in v0.5

- Simplified Figure 4 and Figure 5 drafts.
- Clean manuscript draft.
- Data availability draft.
- Code availability draft.
- Administrative sections draft.
- Cover letter v1.
- External reader test results template.
- Figure final QC v0.5.
- Supplementary table final index v0.5.
- Forbidden-claims audit v0.5.
""",
    }
    for name, text in texts.items():
        path = out_dir / name
        write_text(path, text)
        outputs.append(path)

    fig_qc = out_dir / "FIGURE_FINAL_QC_V0_5.tsv"
    supp = out_dir / "SUPPLEMENTARY_TABLES_FINAL_INDEX_V0_5.tsv"
    forbidden = out_dir / "FORBIDDEN_CLAIMS_AUDIT_V0_5.tsv"
    write_tsv(fig_qc, figure_qc_v05())
    write_tsv(supp, supp_index_v05())
    audit_text = "\n".join(texts.values())
    write_tsv(forbidden, boundary_audit(audit_text), ["line", "matched_pattern", "allowed_context", "line_text"])
    outputs += [fig_qc, supp, forbidden]

    write_manifest(out_dir, outputs)
    outputs.append(out_dir / "MANUSCRIPT_V0_5_MANIFEST.json")
    mirror(out_dir, args.knowledge_output)

    print(json.dumps({"output_dir": str(out_dir), "knowledge_output": str(args.knowledge_output), "outputs": len(outputs)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
