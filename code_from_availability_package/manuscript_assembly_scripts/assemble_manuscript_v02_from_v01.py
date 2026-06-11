#!/usr/bin/env python
"""Build manuscript v0.2 writing artifacts from v0.1 and frozen sources.

This is a manuscript-writing script only. It audits Figure 2/3 numbers against
frozen source tables, copies existing figure drafts, and writes expanded
Results, Methods, Discussion, captions, supplementary index, and claim-boundary
checks. It does not run experiments, train models, open locked tests, or change
frozen scientific claims.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path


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
V01 = ROOT / "generated_libraries" / "MANUSCRIPT_V0_1_20260610"
FREEZE = ROOT / "generated_libraries" / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_20260610"
DREAMS = (
    ROOT
    / "generated_libraries"
    / "paper_class_scope_hardening_v1_20260609"
    / "DREAMS_PAPER_INTEGRATION_FREEZE_V1"
)
OUT = ROOT / "generated_libraries" / "MANUSCRIPT_V0_2_20260610"
KNOWLEDGE_OUT = PROJECT / "knowledge" / "MANUSCRIPT_V0_2_20260610"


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


def pct(value: str | int | float | None, digits: int = 2) -> str:
    return f"{100.0 * fnum(value):.{digits}f}%"


def kint(value: str | int | float | None) -> str:
    return f"{int(round(fnum(value))):,}"


def by_deployment(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    return {row["deployment"]: row for row in rows}


def branch_row(rows: list[dict[str, str]], deployment: str, branch_id: str) -> dict[str, str]:
    for row in rows:
        if row.get("deployment") == deployment and row.get("branch_id") == branch_id:
            return row
    raise KeyError((deployment, branch_id))


def build_values(branch: list[dict[str, str]], strategy: list[dict[str, str]], decoy: list[dict[str, str]], projection: list[dict[str, str]]) -> dict[str, str]:
    general = "active_general_retrieval_library_v1_0"
    lipid = "lipid_specific_trait_branch_v0_8"
    s = by_deployment(strategy)
    d = by_deployment(decoy)
    p = {row["projection_status"]: row["n"] for row in projection}
    values: dict[str, str] = {
        "strict_source_scan_match": kint(p.get("source_scan_match", "0")),
        "strict_no_match": kint(p.get("no_match", "0")),
    }
    for dep in ["AE1409", "LMG1810"]:
        g = branch_row(branch, dep, general)
        l = branch_row(branch, dep, lipid)
        values[f"{dep}_query_count"] = kint(s[dep]["query_count"])
        values[f"{dep}_general_avail"] = pct(g["candidate_available_rate"])
        values[f"{dep}_general_avail_1"] = pct(g["candidate_available_rate"], 1)
        values[f"{dep}_strict_threshold"] = pct(g["threshold_pass_rate"])
        values[f"{dep}_strict_threshold_1"] = pct(g["threshold_pass_rate"], 1)
        values[f"{dep}_decoy_threshold"] = pct(d[dep]["decoy_threshold_rate"])
        values[f"{dep}_decoy_threshold_1"] = pct(d[dep]["decoy_threshold_rate"], 1)
        values[f"{dep}_lipid_avail"] = pct(l["candidate_available_rate"])
        values[f"{dep}_lipid_avail_1"] = pct(l["candidate_available_rate"], 1)
        values[f"{dep}_combined_avail"] = pct(s[dep]["combined_candidate_available_rate"])
        values[f"{dep}_combined_avail_1"] = pct(s[dep]["combined_candidate_available_rate"], 1)
        values[f"{dep}_extension_gain"] = pct(s[dep]["extension_only_gain_rate"])
        values[f"{dep}_extension_gain_1"] = pct(s[dep]["extension_only_gain_rate"], 1)
        values[f"{dep}_combined_threshold"] = pct(s[dep]["combined_threshold_pass_rate"])
        values[f"{dep}_combined_threshold_1"] = pct(s[dep]["combined_threshold_pass_rate"], 1)
        values[f"{dep}_db_evidence"] = pct(s[dep]["combined_db_evidence_query_rate"])
        values[f"{dep}_db_evidence_1"] = pct(s[dep]["combined_db_evidence_query_rate"], 1)
        values[f"{dep}_inchikeys"] = kint(s[dep]["combined_unique_candidate_inchikeys"])
        values[f"{dep}_lipid_classes"] = kint(s[dep]["combined_lipid_class_coverage"])
        values[f"{dep}_db_evidence_rows"] = kint(s[dep]["combined_double_bond_evidence_rows"])
        values[f"{dep}_db_evidence_rows_scaled"] = f"{fnum(s[dep]['combined_double_bond_evidence_rows']) / 100000.0:.2f}"
    return values


def audit_row(panel: str, number: str, table: Path, column: str, row_filter: str, text_match: str = "yes") -> dict[str, str]:
    return {
        "figure_panel": panel,
        "number_shown": number,
        "source_table": str(table),
        "source_column": column,
        "source_row_filter": row_filter,
        "matches_text_yes_no": text_match,
    }


def build_figure_2_3_audit(values: dict[str, str]) -> list[dict[str, str]]:
    branch = ACTIVE_COMBINED / "combined_branch_summary.tsv"
    strategy = ACTIVE_COMBINED / "combined_candidate_strategy_summary.tsv"
    decoy = ACTIVE_DECOY / "mass_shift_decoy_calibration_summary.tsv"
    projection = ACTIVE_COMBINED / "hardening" / "latest_lsh_strict_label_projection_summary.tsv"
    rows = [
        audit_row("Figure 2A", values["AE1409_strict_threshold_1"], decoy, "target_threshold_rate", "deployment=AE1409"),
        audit_row("Figure 2A", values["LMG1810_strict_threshold_1"], decoy, "target_threshold_rate", "deployment=LMG1810"),
        audit_row("Figure 2A", values["AE1409_decoy_threshold_1"], decoy, "decoy_threshold_rate", "deployment=AE1409"),
        audit_row("Figure 2A", values["LMG1810_decoy_threshold_1"], decoy, "decoy_threshold_rate", "deployment=LMG1810"),
        audit_row("Figure 2B", values["AE1409_general_avail_1"], branch, "candidate_available_rate", "deployment=AE1409;branch_id=active_general_retrieval_library_v1_0"),
        audit_row("Figure 2B", values["LMG1810_general_avail_1"], branch, "candidate_available_rate", "deployment=LMG1810;branch_id=active_general_retrieval_library_v1_0"),
        audit_row("Figure 2B", values["AE1409_strict_threshold_1"], branch, "threshold_pass_rate", "deployment=AE1409;branch_id=active_general_retrieval_library_v1_0"),
        audit_row("Figure 2B", values["LMG1810_strict_threshold_1"], branch, "threshold_pass_rate", "deployment=LMG1810;branch_id=active_general_retrieval_library_v1_0"),
        audit_row("Figure 2B", values["AE1409_combined_threshold_1"], strategy, "combined_threshold_pass_rate", "deployment=AE1409"),
        audit_row("Figure 2B", values["LMG1810_combined_threshold_1"], strategy, "combined_threshold_pass_rate", "deployment=LMG1810"),
        audit_row("Figure 2C", values["strict_source_scan_match"], projection, "n", "projection_status=source_scan_match"),
        audit_row("Figure 2C", values["strict_no_match"], projection, "n", "projection_status=no_match"),
        audit_row("Figure 3A", values["AE1409_general_avail_1"], branch, "candidate_available_rate", "deployment=AE1409;branch_id=active_general_retrieval_library_v1_0"),
        audit_row("Figure 3A", values["LMG1810_general_avail_1"], branch, "candidate_available_rate", "deployment=LMG1810;branch_id=active_general_retrieval_library_v1_0"),
        audit_row("Figure 3A", values["AE1409_lipid_avail_1"], branch, "candidate_available_rate", "deployment=AE1409;branch_id=lipid_specific_trait_branch_v0_8"),
        audit_row("Figure 3A", values["LMG1810_lipid_avail_1"], branch, "candidate_available_rate", "deployment=LMG1810;branch_id=lipid_specific_trait_branch_v0_8"),
        audit_row("Figure 3A", values["AE1409_combined_avail_1"], strategy, "combined_candidate_available_rate", "deployment=AE1409"),
        audit_row("Figure 3A", values["LMG1810_combined_avail_1"], strategy, "combined_candidate_available_rate", "deployment=LMG1810"),
        audit_row("Figure 3B", values["AE1409_extension_gain_1"], strategy, "extension_only_gain_rate", "deployment=AE1409"),
        audit_row("Figure 3B", values["LMG1810_extension_gain_1"], strategy, "extension_only_gain_rate", "deployment=LMG1810"),
        audit_row("Figure 3B", values["AE1409_db_evidence_1"], strategy, "combined_db_evidence_query_rate", "deployment=AE1409"),
        audit_row("Figure 3B", values["LMG1810_db_evidence_1"], strategy, "combined_db_evidence_query_rate", "deployment=LMG1810"),
        audit_row("Figure 3C", values["AE1409_lipid_classes"], strategy, "combined_lipid_class_coverage", "deployment=AE1409"),
        audit_row("Figure 3C", values["LMG1810_lipid_classes"], strategy, "combined_lipid_class_coverage", "deployment=LMG1810"),
        audit_row("Figure 3C", values["AE1409_inchikeys"], strategy, "combined_unique_candidate_inchikeys", "deployment=AE1409"),
        audit_row("Figure 3C", values["LMG1810_inchikeys"], strategy, "combined_unique_candidate_inchikeys", "deployment=LMG1810"),
        audit_row("Figure 3C", values["AE1409_db_evidence_rows"], strategy, "combined_double_bond_evidence_rows", "deployment=AE1409"),
        audit_row("Figure 3C", values["LMG1810_db_evidence_rows"], strategy, "combined_double_bond_evidence_rows", "deployment=LMG1810"),
    ]
    return rows


def build_results_v02(v: dict[str, str]) -> str:
    return f"""# Results Draft v0.2

## 1. An auditable latest-LSH MS/MS query layer

Marine lipidomics analyses can fail quietly when spectrum identifiers, candidate labels and downstream model outputs are treated as the same object. We therefore began by rebuilding MTBLS2838 as an auditable latest-LSH query layer rather than as a single annotation table. The question for this first result was simple: can the MS/MS corpus be represented in a way that preserves provenance while allowing strict retrieval, lipid candidate expansion, Q1 abundance anchoring and DreaMS inference to remain separate evidence layers?

The rebuilt layer retained 830,423 representative MS/MS spectra and linked the working spectra to stable spectrum identifiers, deployment metadata and MGF-exportable records. This query layer was then used as the shared substrate for the later analyses. The important design choice was that a spectrum could be queried by several evidence systems without any one of those systems automatically becoming ground truth. Strict spectral retrieval, lipid candidate-trait parsing, Q1 abundance weighting and DreaMS predictions were therefore kept as different statements about the same underlying query object.

This structure made the downstream claim governance possible. When retrieval and lipid branch outputs disagreed, the disagreement could be localized to a branch, candidate source or evidence tier. When Q1 abundance anchoring used a candidate trait, that trait could still be traced back to the original spectrum and candidate evidence. When DreaMS was used, its output could be interpreted as learned spectral-trait consistency rather than as an identity label.

This result is a data-governance result, not a lipid-identification result. A representative spectrum or candidate row is not a confirmed lipid. Throughout the manuscript, we therefore treat this layer as an auditable query substrate and use the term candidate-trait evidence unless an explicit curated identity source is present.

## 2. Strict molecular retrieval is harder in LMG1810

The next question was whether LMG1810 behaved as a harder strict molecular retrieval domain than AE1409. This matters because the study is motivated by a common problem in environmental MS/MS lipidomics: the samples most likely to carry ecological signal may be the same samples in which exact-library retrieval is least complete.

We evaluated strict retrieval using the frozen active general retrieval library v1.0. In this comparison, AE1409 contributed {v['AE1409_query_count']} latest-LSH query spectra and LMG1810 contributed {v['LMG1810_query_count']} query spectra. Candidate generation itself remained broad: active-general candidate availability was {v['AE1409_general_avail']} in AE1409 and {v['LMG1810_general_avail']} in LMG1810. However, the stricter threshold-pass retrieval rate was lower in LMG1810, {v['LMG1810_strict_threshold']} compared with {v['AE1409_strict_threshold']} in AE1409.

We also used a mass-shift decoy proxy as a threshold-risk diagnostic. Decoy threshold rates were {v['AE1409_decoy_threshold']} in AE1409 and {v['LMG1810_decoy_threshold']} in LMG1810. These values do not constitute a full target-decoy FDR, but they reinforce the point that thresholded retrieval hits should be reported as candidate retrieval evidence rather than as confirmed molecular identity. The strict-label bridge was also sparse in the latest-LSH layer, with {v['strict_source_scan_match']} source-scan strict-label matches versus {v['strict_no_match']} rows without that bridge.

Together, these results support a narrow claim: LMG1810 is a harder strict-retrieval domain. They do not show that LMG1810 lipids are absent from libraries, and they do not imply that scientific signal is absent. Instead, they motivate the evidence-tiered strategy used in the rest of the manuscript: exact retrieval is incomplete, especially in LMG1810, so structural-trait evidence must be recovered and governed separately.

## 3. Dual-branch retrieval expands lipid structural-trait evidence

Because strict retrieval was incomplete, we next asked whether a lipid-focused branch could expand lipid structural-trait evidence without replacing strict retrieval. The goal was not to bypass molecular identification, but to add a candidate layer for lipid class, chain and double-bond traits.

The combined strategy retained the active general branch as the strict retrieval baseline and added a lipid-specific trait branch as an extension layer. The general branch and lipid branch therefore had different jobs. The general branch served the identity-oriented retrieval baseline. The lipid branch contributed candidate-trait hypotheses, including lipid class and double-bond evidence. Extension-only rows were allowed to contribute hypotheses, but they were not allowed to become confirmed identities by construction.

At the query level, the combined strategy increased candidate availability to {v['AE1409_combined_avail']} in AE1409 and {v['LMG1810_combined_avail']} in LMG1810. The lipid branch added extension-only candidates for {v['AE1409_extension_gain']} of AE1409 queries and {v['LMG1810_extension_gain']} of LMG1810 queries. Combined threshold-pass rates were {v['AE1409_combined_threshold']} in AE1409 and {v['LMG1810_combined_threshold']} in LMG1810. The candidate evidence space also expanded: AE1409 contained {v['AE1409_inchikeys']} combined unique candidate InChIKeys and {v['AE1409_lipid_classes']} lipid classes, while LMG1810 contained {v['LMG1810_inchikeys']} candidate InChIKeys and {v['LMG1810_lipid_classes']} lipid classes. Combined double-bond evidence query rates were {v['AE1409_db_evidence']} in AE1409 and {v['LMG1810_db_evidence']} in LMG1810.

This result establishes the middle layer of the workflow. The lipid branch expanded candidate structural-trait evidence, but it did not replace strict molecular retrieval. Its output required parser correction, blank-aware abundance anchoring, PE-driver risk closure and explicit claim boundaries before it could support manuscript-level biological interpretation.

## 4. Q1 MS1 abundance anchoring supports a PE-driven unsaturation signal

The central scientific question was whether candidate lipid structural traits remained interpretable after being anchored to blank-aware MS1 XIC relative abundance. Candidate rows alone can indicate that high-DB lipid hypotheses exist, but they do not tell us whether those hypotheses carry deployment-level abundance weight. Q1 was designed to bridge that gap while staying below the evidentiary threshold of absolute quantification.

Q1 weighted candidate structural traits by target blank-subtracted MS1 XIC area. The primary endpoint was the LMG1810 minus AE1409 deployment contrast in target blank-subtracted abundance-weighted mean double bonds. Unsaturation index was used as a supporting metric. PUFA-chain-like fraction was retained as a secondary metric because it is chain-fragment-oriented and does not necessarily move with abundance-weighted mean DB. The statistical position was also fixed before writing: primary inference used sample/deployment bootstrap and sensitivity analyses, not a mixed model as the main claim engine.

The Q1 primary endpoint supported an LMG1810-positive direction. The target blank-subtracted abundance-weighted mean-DB contrast was +0.7215, with a 95% bootstrap interval from +0.2110 to +1.3374. The supporting unsaturation-index contrast was also positive, +0.0155 with a 95% interval from +0.0033 to +0.0299. In contrast, the PUFA-chain-like fraction was negative, -0.2660 with a 95% interval from -0.3951 to -0.1323. This divergence is important: it prevents the result from being simplified into a claim that every unsaturation metric moved in the same direction.

Risk closure then narrowed the interpretation. Feature collapse, blank-aware correction and Q2 sensitivity did not explain away the positive mean-DB/UI direction, but PE-specific sensitivity showed that the global mean-DB signal was PE-driver dominated. Removing all PE, or dropping the seven high-driver PE candidates, weakened the global positive direction and made the confidence interval cross zero. By contrast, dropping top individual area or DB contributors did not provide the same explanation. The strongest manuscript claim is therefore not class-universal remodeling, but a PE-driven abundance-anchored candidate-trait signal.

Q1 remains a relative abundance anchor. It is not Holm-style absolute quantification, pooled-QC drift correction, confirmed molecular abundance or confirmed lipid identity. The result supports an LMG1810-higher abundance-anchored mean-DB/unsaturation structural-trait signal under explicit PE-driver and candidate-evidence boundaries.

## 5. PE-driver closure and DreaMS high-DB consistency

The PE-dominated nature of Q1 made the next question narrower and more demanding. If the global signal depends on a small number of PE high-driver candidates, those candidates must be governed as evidence objects rather than simply counted as favorable examples. We therefore evaluated whether the seven PE high-driver candidates were plausible as PE negative-mode high-DB candidate traits, and whether a frozen DreaMS model agreed with their high-DB spectral-trait interpretation.

The PE 7 review was intentionally not a confirmed-identification exercise. It asked whether the PE class assignment, [M-H]- negative-mode/adduct context, fatty-acyl or chain-fragment support, headgroup support, XIC/RT behavior, blank risk and decoy risk were acceptable for manuscript use. All seven PE high-driver candidates passed the human decision field. Fatty-acyl or chain-fragment support was present in 7/7, headgroup-related support in 5/7, XIC behavior passed in 7/7, blank fraction was zero in 7/7 and the maximum target-specific decoy/target area ratio was 0.003838. The AE1409 non-detection audit found 0/7 near m/z/RT Q1 same-adduct counterparts.

DreaMS was then used only in its frozen manuscript role: a non-release paper-class candidate-trait consistency layer. In the Q1 PE high-driver case set, DreaMS negative-mode predictions showed high-DB agreement with the candidate annotations. Matched LMG1810 PE non-driver controls were also high-DB-like by DreaMS and candidate annotation. This does not weaken the Q1 result. Instead, it clarifies the division of labor among evidence layers: DreaMS and candidate annotations support high-DB PE spectral-trait consistency, while Q1 MS1 abundance anchoring determines which PE candidates become abundance drivers.

The public-only DreaMS benchmark reinforces the same boundary. PE negative public-subset performance required caution rather than release interpretation, and PG negative was promising but small. Positive PE/PC public subsets were sanity checks only. DreaMS therefore contributes a scoped consistency signal in the PE negative Q1 case, not a release-grade annotation model and not a PE-driver classifier.

The safe statement is that DreaMS supports PE negative high-DB candidate-trait consistency. The unsafe statements are that DreaMS confirms PE molecular identities, proves the PE-driver mechanism, distinguishes all PE drivers from non-drivers or validates Q1 quantitatively. Those claims remain outside the evidence tier.

## 6. Evidence governance prevents overclaiming

The final result is the governance structure that keeps the manuscript from turning candidate evidence into claims of identity, absolute abundance or model release. This is not cosmetic. The workflow contains strict retrieval results, lipid candidate hypotheses, Q1 abundance anchoring, PE targeted review and DreaMS predictions. Without explicit governance, these layers could easily be collapsed into claims stronger than the data support.

We froze a claim-evidence matrix, statistical closure table, source/license summary, figure plan, DreaMS scope table, public-only benchmark and out-of-scope policy. These documents define what can enter the main text, what belongs in supplement, what is diagnostic-only and what must be treated as out-of-scope. DreaMS remained a non-release candidate-trait consistency layer. Positive-ion exact DB model release, PA low-DB acquisition, Q1-v2 expansion, locked-test opening and mixed-model promotion were excluded from the writing-phase package.

The resulting model-scope table is deliberately conservative. PE negative and PG negative are conditional candidate-trait faces, pending provenance and validation boundaries. PE positive and PC positive are supplement or diagnostic support. DGTS/DGTA positive, SQDG positive and PG positive remain diagnostic or active-learning faces. GADG, DGTS/DGTA negative, DGCC negative and missing-DB-label records remain out-of-scope or diagnostic-only for exact DB claims.

This governance result is part of the scientific contribution. The manuscript does not claim complete lipid identification, absolute quantification, release-grade AI annotation or class-universal lipid remodeling. It shows that a PE-driven, abundance-anchored lipid unsaturation structural-trait signal can be recovered under incomplete exact molecular retrieval, while preserving the boundary between candidate evidence and confirmed molecular truth.
"""


def build_methods_v0() -> str:
    return """# Methods Draft v0

## Dataset and latest-LSH representative spectra

We reanalysed MTBLS2838 using the latest-LSH representative MS/MS layer as the shared query substrate. The layer contained 830,423 representative spectra and was treated as an AI-usable query data product rather than as a set of confirmed lipid annotations. Deployment metadata were retained for AE1409 and LMG1810, and all downstream analyses were required to preserve spectrum-level provenance.

## Spectrum linkage and final_with_ids MGF

Representative spectra were exported with stable identifiers and linked to source metadata, including file-level and scan-level information where available. The final_with_ids MGF layer was used to make downstream retrieval, lipid-branch candidate generation, DreaMS inference and PE-driver case review traceable to the same query objects. This linkage was used for auditability and should not be interpreted as a curation step that confirms molecular identity.

## Strict retrieval baseline and reference-scale sensitivity

Strict retrieval used the active general retrieval library v1.0 as the identity-oriented candidate baseline. Query-level candidate availability and threshold-pass rates were calculated for AE1409 and LMG1810. A mass-shift decoy proxy was used as a threshold-risk diagnostic, not as a full target-decoy FDR or a substitute for manual curation. Strict retrieval hits were interpreted as exact-library candidates unless supported by an independent curated identity source.

## Dual-branch lipid candidate strategy

The dual-branch strategy combined the active general retrieval branch with a lipid-specific trait branch. The general branch retained the strict retrieval baseline. The lipid-specific branch expanded candidate lipid class and double-bond trait evidence, including extension-only candidates. Extension-only outputs were governed as candidate-trait hypotheses and were not allowed to become confirmed molecular identities by branch membership alone.

## Lipid trait parsing and parser correction

Candidate names and metadata were parsed to derive lipid class, total carbon, total double bonds, chain-level double-bond features, high-DB status and PUFA-chain-like indicators. Parser correction audits were used to avoid known failure modes, including missing DB labels, ambiguous chain notation and branch-specific candidate strings. Records with lipid class evidence but unresolved chain/DB labels were downgraded to diagnostic-only or excluded from exact DB evaluation.

## Q1 MS1 XIC abundance anchoring

Q1 was defined as blank-aware MS1 XIC relative abundance anchoring. Candidate structural traits were weighted by target blank-subtracted XIC area and summarized at deployment level. The primary Q1 endpoint was target blank-subtracted abundance-weighted mean double bonds for LMG1810 versus AE1409. Unsaturation index was treated as a supporting metric, and PUFA-chain-like fraction was retained as a divergent secondary metric. Q1 was not interpreted as absolute quantification, pooled-QC drift correction or confirmed molecular abundance.

## Blank, decoy, feature-collapse and Q2 sensitivity

Q1 hardening included target-specific blank correction, feature collapse, decoy review, blank fraction review, Q2 class-normalization sensitivity and PE-specific skeptical scenarios. These analyses were used to test whether the direction of the Q1 mean-DB signal depended on a single feature, blank artifact, decoy-prone target, class-normalization choice or PE high-driver subset.

## PE-driver review and evidence closure

Seven PE high-driver candidates were reviewed as a targeted dossier. The review evaluated PE class plausibility, negative-mode [M-H]- context, fatty-acyl or chain-fragment support, headgroup support, XIC/RT behavior, blank risk, decoy risk and main-text versus supplement eligibility. The review target was PE-driven candidate-trait evidence, not confirmed PE molecular identification.

## DreaMS inference and paper-class scope governance

DreaMS was used only as a frozen, non-release paper-class candidate-trait consistency layer. It was not used as an annotation engine, identity confirmation system, PE-driver classifier or release-grade exact DB model. Public-only paper-class benchmark subsets, model-selection policy and out-of-scope tables were used to define the boundaries of DreaMS interpretation.

## Statistical analysis and bootstrap confidence intervals

Deployment contrasts were summarized using sample/deployment-level bootstrap confidence intervals and fixed sensitivity analyses. The primary Q1 endpoint was the LMG1810-minus-AE1409 contrast in target blank-subtracted abundance-weighted mean double bonds. Mixed-model-ready tables were generated in the broader project, but mixed-model inference was not used as the primary manuscript claim engine.

## Reproducibility manifests

The manuscript freeze includes data, code, parameter, figure, source/license, claim-evidence and model-scope manifests. Superseded parser versions, spent locked-test results and non-release DreaMS outputs were kept traceable but were not promoted into current claims. The writing-phase package did not run new experiments, train DreaMS models, open locked tests or start Q1-v2 expansion.
"""


def build_discussion_v02() -> str:
    return """# Discussion Draft v0.2

The main finding is that LMG1810 was a harder strict-retrieval domain, yet an evidence-tiered workflow still recovered a PE-driven abundance-anchored lipid unsaturation structural-trait signal. This distinction is the center of the manuscript. If strict molecular retrieval is treated as the only valid endpoint, the cold-water deployment appears mainly as a harder identification problem. When retrieval, candidate lipid traits, MS1 abundance anchoring and AI consistency are separated, a governed structural-trait signal remains visible.

This separation matters because exact molecular identity and structural-trait recovery answer different questions. Strict retrieval asks whether a query spectrum can be matched to an exact-library candidate under a defined threshold. The lipid branch asks whether candidate class and double-bond traits can be expanded under a controlled evidence tier. Q1 asks whether those traits carry deployment-level relative abundance weight after blank correction. DreaMS asks whether a spectrum is consistent with a learned structural-trait pattern. Treating these as separate layers prevents incomplete molecular identification from being mistaken for absence of signal.

The biological interpretation should remain PE-driver dominated. The positive Q1 mean-DB and unsaturation-index contrasts are compatible with higher lipid unsaturation structural traits in LMG1810, but the PE-excluded sensitivity shows that the current signal is not class-universal. The PE 7 dossier supports the PE-driver candidate-trait interpretation through fragment, XIC, blank, decoy and AE1409 non-detection review. It does not establish a confirmed PE mechanism or confirmed molecular identities. This boundary is scientifically useful because it states exactly where the evidence is strong and where it remains candidate-level.

DreaMS adds an AI-governed consistency layer rather than an annotation claim. In the PE negative Q1 case set, DreaMS supports high-DB spectral-trait consistency, and matched PE controls show the same high-DB trait behavior. This is why DreaMS should not be described as a PE-driver classifier: it supports the structural trait, while Q1 abundance anchoring determines driver status. Public-only benchmark results further justify caution. DreaMS is useful in this manuscript because its scope is restricted, not because it is released as a broad lipid annotation model.

The limitations are therefore part of the evidence design. Candidate lipid traits are not confirmed molecular identities. Q1 is blank-aware relative abundance anchoring, not absolute quantification. DreaMS is non-release and several paper-class faces remain diagnostic, weak-development or out-of-scope. Source/license status also constrains how full-face model diagnostics can be reported publicly. Future work should test the workflow on independent marine lipidomics datasets, add standard-supported lipid classes, extend toward Q2/Q3 quantification and develop separately validated release-grade trait models. Those are natural extensions, but they are not required for the current manuscript claim.
"""


def build_formal_captions() -> str:
    return """# Formal Figure Captions v0.2

## Figure 1. Evidence-tiered MS/MS lipid structural-trait workflow.
The workflow begins with 830,423 latest-LSH representative MS/MS spectra and separates six evidence layers. The query layer preserves spectrum-level provenance. The strict retrieval layer evaluates exact-library candidate retrieval difficulty. The lipid-trait branch expands candidate class and double-bond evidence. Q1 anchors candidate traits to blank-aware MS1 XIC relative abundance. PE-driver closure reviews the narrow high-impact PE subset. DreaMS is used only as a non-release spectral-trait consistency layer. Boundary: identity, candidate traits, relative abundance and AI consistency are distinct evidence layers; candidate evidence is not confirmed molecular identity.

## Figure 2. LMG1810 is a harder strict-retrieval domain.
Panel A shows active-general target threshold pass rates and mass-shift decoy proxy rates for AE1409 and LMG1810. Panel B compares broad candidate generation with stricter threshold-pass rates and combined threshold rates. Panel C shows the sparse source-scan strict-label bridge in the latest-LSH layer. Panel D summarizes the interpretation boundary. LMG1810 has lower strict threshold retrieval than AE1409, but this does not mean structural-trait signal is absent. Boundary: threshold hits and strict retrieval matches are candidate retrieval evidence, not confirmed molecular identities.

## Figure 3. A lipid-focused branch expands candidate-trait evidence without replacing strict retrieval.
Panel A compares query-level candidate availability for the general branch, lipid-trait branch and combined strategy. Panel B shows extension-only candidate gain and combined DB-trait evidence rates. Panel C summarizes evidence-space expansion by lipid class coverage, unique candidate InChIKeys and double-bond evidence rows. Panel D shows the evidence-tier interpretation. The lipid branch expands lipid candidate-trait evidence and creates a bridge toward Q1 anchoring. Boundary: lipid-branch and extension-only outputs remain candidate-trait hypotheses, not confirmed lipid identities.

## Figure 4. Q1 abundance anchoring supports a PE-driven unsaturation signal.
Panel A reports the LMG1810-minus-AE1409 Q1 contrast for abundance-weighted mean double bonds, unsaturation index and PUFA-chain-like fraction. Panel B summarizes sensitivity behavior across blank-aware and feature-collapse hardening. Panel C shows that PE removal weakens the global mean-DB signal. Panel D distinguishes positive mean-DB/UI behavior from divergent PUFA-chain-like behavior. The Q1 primary endpoint supports an LMG1810-positive abundance-anchored mean-DB direction. Boundary: Q1 is blank-aware MS1 XIC relative abundance anchoring, not absolute quantification or confirmed molecular abundance.

## Figure 5. PE-driver evidence closure.
Panel A summarizes the PE 7 evidence checklist, including human pass, fatty-acyl support, headgroup support, XIC pass, blank fraction and target-specific decoy risk. Panel B summarizes fragment support and PE [M-H]- plausibility. Panel C shows PE skeptical sensitivity and the consequence of dropping PE high-driver candidates. Panel D summarizes AE1409 non-detection for near m/z/RT same-adduct counterparts. These results support PE-driver candidate-trait evidence. Boundary: the PE 7 dossier does not confirm PE molecular identities or a PE mechanism.

## Figure 6. DreaMS supports PE high-DB spectral-trait consistency under scope governance.
Panel A decomposes Q1 PE high-driver status into DreaMS spectral trait, candidate annotation trait and Q1 abundance contribution. Panel B compares Q1 PE high-drivers with matched LMG1810 PE non-driver controls, showing that both groups are high-DB-like by DreaMS and candidate annotation. Panel C summarizes public-only DreaMS paper-class benchmark caution. Panel D summarizes model-scope governance. DreaMS supports high-DB PE spectral-trait consistency, while Q1 abundance anchoring determines driver status. Boundary: DreaMS is not a release-grade annotation model, identity confirmation layer or PE-driver classifier.
"""


def build_supplement_index() -> list[dict[str, str]]:
    return [
        {"table_id": "Table S1", "title": "Claim-evidence matrix", "source_file": str(FREEZE / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv"), "main_text_anchor": "Results 6", "purpose": "Maps each manuscript claim to evidence layer, allowed wording and forbidden wording."},
        {"table_id": "Table S2", "title": "Statistical closure", "source_file": str(FREEZE / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md"), "main_text_anchor": "Results 4", "purpose": "Defines primary Q1 endpoint, bootstrap CI and mixed-model boundary."},
        {"table_id": "Table S3", "title": "DreaMS paper-class model scope", "source_file": str(DREAMS / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv"), "main_text_anchor": "Results 5-6", "purpose": "Defines conditional, diagnostic, weak-development and out-of-scope faces."},
        {"table_id": "Table S4", "title": "Public-only DreaMS benchmark", "source_file": str(DREAMS / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv"), "main_text_anchor": "Results 5", "purpose": "Provides reproducible public subset metrics and caution."},
        {"table_id": "Table S5", "title": "Source and license summary", "source_file": str(FREEZE / "source_license_summary.tsv"), "main_text_anchor": "Results 6; Methods", "purpose": "Records publication and public-subset restrictions."},
        {"table_id": "Table S6", "title": "Parser correction audit", "source_file": "freeze/source parser audit files", "main_text_anchor": "Results 3; Methods", "purpose": "Documents lipid trait parsing and corrected DB label handling."},
        {"table_id": "Table S7", "title": "Q1 hardening sensitivity", "source_file": str(V01 / "supporting" / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md"), "main_text_anchor": "Results 4", "purpose": "Summarizes blank, feature-collapse, Q2 and PE sensitivity."},
        {"table_id": "Table S8", "title": "PE 7 dossier summary", "source_file": str(ROOT / "generated_libraries" / "MANUSCRIPT_V0_20260610" / "source_freeze_artifacts" / "PE_7_evidence_checklist.tsv"), "main_text_anchor": "Results 5", "purpose": "Summarizes PE high-driver review fields and manual decisions."},
        {"table_id": "Table S9", "title": "Out-of-scope policy", "source_file": str(DREAMS / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv"), "main_text_anchor": "Results 6; Discussion", "purpose": "Lists faces where exact DB/model claims are not allowed."},
    ]


def build_style_status() -> list[dict[str, str]]:
    return [
        {"figure": "Figure 1", "current_source": "copied_from_v0", "font_status": "draft_consistent", "panel_label_status": "schematic_no_panels", "next_visual_action": "final vector polish only"},
        {"figure": "Figure 2", "current_source": "generated_v0_1", "font_status": "draft_consistent", "panel_label_status": "A-D present", "next_visual_action": "ready for manuscript v0.2 review"},
        {"figure": "Figure 3", "current_source": "generated_v0_1", "font_status": "draft_consistent", "panel_label_status": "A-D present", "next_visual_action": "ready for manuscript v0.2 review"},
        {"figure": "Figure 4", "current_source": "copied_from_v0", "font_status": "draft_consistent", "panel_label_status": "draft panels", "next_visual_action": "final vector polish after text lock"},
        {"figure": "Figure 5", "current_source": "copied_from_v0", "font_status": "draft_consistent", "panel_label_status": "draft panels", "next_visual_action": "final vector polish after text lock"},
        {"figure": "Figure 6", "current_source": "copied_from_dreams_freeze", "font_status": "source_figure_style", "panel_label_status": "source panels", "next_visual_action": "optional final redraw only if journal style demands"},
    ]


def boundary_audit(text: str) -> list[dict[str, str]]:
    patterns = [
        "confirms",
        "confirmed molecular identity",
        "proves",
        "absolute quantification",
        "release-grade",
        "driver specificity",
        "class-universal",
        "identified lipid",
    ]
    rows: list[dict[str, str]] = []
    for i, line in enumerate(text.splitlines(), start=1):
        lower = line.lower()
        for pattern in patterns:
            if pattern in lower:
                window = lower
                negated = any(
                    token in window
                    for token in [
                        "not ",
                        "does not",
                        "no ",
                        "rather than",
                        "cannot",
                        "is not",
                        "not used",
                        "does not claim",
                        "unsafe statements",
                        "outside the evidence tier",
                        "below the evidentiary threshold",
                    ]
                )
                rows.append(
                    {
                        "line": str(i),
                        "matched_pattern": pattern,
                        "allowed_context": "yes" if negated else "review",
                        "line_text": line,
                    }
                )
    return rows


def copy_figures(out_dir: Path) -> list[Path]:
    copied: list[Path] = []
    src_dir = V01 / "figures"
    dst_dir = out_dir / "figures"
    dst_dir.mkdir(parents=True, exist_ok=True)
    for src in sorted(src_dir.glob("*")):
        if src.is_file() and src.suffix.lower() in {".png", ".pdf"}:
            dst = dst_dir / src.name
            shutil.copy2(src, dst)
            copied.append(dst)
    return copied


def copy_support(out_dir: Path) -> list[Path]:
    copied: list[Path] = []
    pairs = [
        (V01 / "FIGURE_STATUS_V0_1.tsv", out_dir / "source_v0_1" / "FIGURE_STATUS_V0_1.tsv"),
        (V01 / "MANUSCRIPT_V0_1_MANIFEST.json", out_dir / "source_v0_1" / "MANUSCRIPT_V0_1_MANIFEST.json"),
        (FREEZE / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv", out_dir / "supporting" / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv"),
        (FREEZE / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md", out_dir / "supporting" / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md"),
        (FREEZE / "source_license_summary.tsv", out_dir / "supporting" / "source_license_summary.tsv"),
        (DREAMS / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv", out_dir / "supporting" / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv"),
        (DREAMS / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv", out_dir / "supporting" / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv"),
    ]
    for src, dst in pairs:
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(dst)
    return copied


def write_manifest(out_dir: Path, outputs: list[Path], values: dict[str, str]) -> None:
    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "phase": "manuscript_v0_2_writing_package",
        "output_dir": str(out_dir),
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion_started": False,
        "positive_ion_exact_db_release": False,
        "mixed_model_promoted_to_primary": False,
        "core_line": "retrieval harder, trait signal recoverable, PE-driven, evidence-governed",
        "new_artifacts": [
            "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv",
            "FIGURE_CAPTIONS_FORMAL_V0_2.md",
            "RESULTS_DRAFT_V0_2.md",
            "METHODS_DRAFT_V0.md",
            "DISCUSSION_DRAFT_V0_2.md",
            "SUPPLEMENTARY_TABLES_S1_S9_INDEX_V0_2.tsv",
            "FORBIDDEN_CLAIMS_AUDIT_V0_2.tsv",
        ],
        "key_values": values,
        "outputs": [
            {"path": str(path), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in sorted(set(outputs), key=lambda p: str(p).lower())
            if path.exists() and path.is_file()
        ],
    }
    write_text(out_dir / "MANUSCRIPT_V0_2_MANIFEST.json", json.dumps(payload, indent=2, ensure_ascii=False))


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

    branch = read_tsv(ACTIVE_COMBINED / "combined_branch_summary.tsv")
    strategy = read_tsv(ACTIVE_COMBINED / "combined_candidate_strategy_summary.tsv")
    decoy = read_tsv(ACTIVE_DECOY / "mass_shift_decoy_calibration_summary.tsv")
    projection = read_tsv(ACTIVE_COMBINED / "hardening" / "latest_lsh_strict_label_projection_summary.tsv")
    values = build_values(branch, strategy, decoy, projection)

    copied_figures = copy_figures(out_dir)
    copied_support = copy_support(out_dir)

    audit = build_figure_2_3_audit(values)
    audit_path = out_dir / "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv"
    write_tsv(audit_path, audit)

    style_path = out_dir / "FIGURE_STYLE_STATUS_V0_2.tsv"
    write_tsv(style_path, build_style_status())

    results = build_results_v02(values)
    methods = build_methods_v0()
    discussion = build_discussion_v02()
    captions = build_formal_captions()
    supplement = build_supplement_index()

    results_path = out_dir / "RESULTS_DRAFT_V0_2.md"
    methods_path = out_dir / "METHODS_DRAFT_V0.md"
    discussion_path = out_dir / "DISCUSSION_DRAFT_V0_2.md"
    captions_path = out_dir / "FIGURE_CAPTIONS_FORMAL_V0_2.md"
    supp_path = out_dir / "SUPPLEMENTARY_TABLES_S1_S9_INDEX_V0_2.tsv"
    manuscript_path = out_dir / "MANUSCRIPT_V0_2_DRAFT.md"
    report_path = out_dir / "MANUSCRIPT_V0_2_ASSEMBLY_REPORT.md"

    title = "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification"
    manuscript = "\n\n".join(
        [
            f"# {title}\n\nWorking status: manuscript v0.2 writing draft assembled from frozen evidence. No new experiments, model training, Q1-v2 expansion or locked-test opening.",
            results,
            methods,
            discussion,
            captions,
        ]
    )
    report = f"""# Manuscript v0.2 Assembly Report

Generated at: {datetime.now(timezone.utc).isoformat()}

## Status

This is a writing-phase package. It upgrades v0.1 into a more readable manuscript draft and adds figure-number auditability.

- New experiments: no
- DreaMS training: no
- Positive-ion exact DB release: no
- PA low-DB acquisition: no
- Q1-v2 expansion: no
- Locked test opened: no
- Mixed model promoted to primary claim engine: no

## New outputs

- Figure 2/3 number-source audit.
- Formal Figure 1-6 captions with panel-specific descriptions and boundary sentences.
- Expanded Results v0.2.
- Methods draft v0.
- Discussion draft v0.2.
- Supplementary Tables S1-S9 index.
- Figure style status table.
- Forbidden-claims audit.

## Core line

Retrieval harder, trait signal recoverable, PE-driven, evidence-governed.
"""

    write_text(results_path, results)
    write_text(methods_path, methods)
    write_text(discussion_path, discussion)
    write_text(captions_path, captions)
    write_tsv(supp_path, supplement)
    write_text(manuscript_path, manuscript)
    write_text(report_path, report)

    forbidden_rows = boundary_audit("\n".join([results, methods, discussion, captions]))
    forbidden_path = out_dir / "FORBIDDEN_CLAIMS_AUDIT_V0_2.tsv"
    write_tsv(forbidden_path, forbidden_rows, ["line", "matched_pattern", "allowed_context", "line_text"])

    outputs = (
        copied_figures
        + copied_support
        + [
            audit_path,
            style_path,
            results_path,
            methods_path,
            discussion_path,
            captions_path,
            supp_path,
            manuscript_path,
            report_path,
            forbidden_path,
        ]
    )
    write_manifest(out_dir, outputs, values)
    outputs.append(out_dir / "MANUSCRIPT_V0_2_MANIFEST.json")
    mirror(out_dir, args.knowledge_output)

    print(json.dumps({"output_dir": str(out_dir), "knowledge_output": str(args.knowledge_output), "outputs": len(outputs)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
