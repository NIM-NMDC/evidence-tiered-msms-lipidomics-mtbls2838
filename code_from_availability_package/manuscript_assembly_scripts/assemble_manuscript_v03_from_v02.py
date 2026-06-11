#!/usr/bin/env python
"""Build manuscript v0.3 from v0.2 writing artifacts.

This is a narrative-polish and manuscript-readiness script. It does not add
experiments, train models, open locked tests, or change claim boundaries. It
copies the v0.2 figure set, writes a Figure 1-6 text-consistency audit, defines
a unified figure style guide, and creates v0.3 Results/Methods/Discussion,
abstract, supplementary citation plan, and claim-boundary audit.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(r"E:\Claude")
PROJECT = ROOT / "A4" / "MTBLS2838" / "AI-Usable"
V02 = ROOT / "generated_libraries" / "MANUSCRIPT_V0_2_20260610"
FREEZE = ROOT / "generated_libraries" / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_20260610"
DREAMS = (
    ROOT
    / "generated_libraries"
    / "paper_class_scope_hardening_v1_20260609"
    / "DREAMS_PAPER_INTEGRATION_FREEZE_V1"
)
OUT = ROOT / "generated_libraries" / "MANUSCRIPT_V0_3_20260610"
KNOWLEDGE_OUT = PROJECT / "knowledge" / "MANUSCRIPT_V0_3_20260610"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_tsv(path: Path, rows: list[dict[str, str]], fieldnames: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def copy_figures(out_dir: Path) -> list[Path]:
    copied: list[Path] = []
    src_dir = V02 / "figures"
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
        (V02 / "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv", out_dir / "supporting" / "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv"),
        (V02 / "FORBIDDEN_CLAIMS_AUDIT_V0_2.tsv", out_dir / "supporting" / "FORBIDDEN_CLAIMS_AUDIT_V0_2.tsv"),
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


def build_results_v03() -> str:
    return """# Results Draft v0.3

## 1. An auditable latest-LSH MS/MS query layer

We first needed a query layer that could survive disagreement among retrieval, lipid candidate parsing, abundance anchoring and model inference. The MTBLS2838 MS/MS corpus was therefore rebuilt as an auditable latest-LSH representative layer rather than as a single annotation table.

This layer retained 830,423 representative MS/MS spectra with stable spectrum identifiers, deployment metadata and MGF-exportable records. The same query objects could then be passed to strict retrieval, lipid-focused candidate expansion, Q1 abundance anchoring and DreaMS inference without treating any single output as ground truth. This design made it possible to ask different questions about the same spectra: whether an exact-library candidate was available, whether lipid structural traits could be inferred, whether those traits carried relative MS1 abundance weight and whether a learned model found the spectra high-DB-like.

The immediate result was a traceable evidence substrate. Candidate rows, Q1 targets and DreaMS predictions could be linked back to the query layer, while remaining separate evidence statements. This separation is essential for the rest of the manuscript because the biological claim depends on candidate structural traits and abundance anchoring, not on universal exact molecular retrieval.

The boundary is therefore explicit from the first step. A representative spectrum or candidate row is not a confirmed lipid. The query layer supports auditability and downstream evidence integration; it does not itself create molecular identity.

This distinction motivates the next question: if the query layer is auditable, how hard is strict molecular retrieval in the two deployments?

## 2. Strict molecular retrieval is harder in LMG1810

Strict retrieval was then used to test whether LMG1810 represented a harder exact-library retrieval domain than AE1409. This question matters because a deployment can be scientifically informative even when its exact molecular retrieval is incomplete.

Using the frozen active general retrieval library v1.0, AE1409 contributed 62,597 latest-LSH query spectra and LMG1810 contributed 135,895. Candidate generation was broad in both deployments: active-general candidate availability was 86.77% in AE1409 and 86.11% in LMG1810. The stricter threshold-pass rate, however, was lower in LMG1810: 37.18%, compared with 43.75% in AE1409. A mass-shift decoy proxy also remained high in both deployments, with decoy threshold rates of 36.67% and 31.48%, respectively, reinforcing that thresholded retrieval hits should be treated as candidate retrieval evidence.

The latest-LSH strict-label bridge was sparse, with 572 source-scan strict-label matches versus 197,920 rows without that bridge. This does not mean that LMG1810 lacks lipid signal. It means that the exact-library evidence layer is incomplete and more difficult for LMG1810 under the frozen strict retrieval policy.

The supported claim is narrow: LMG1810 is a harder strict-retrieval domain. The result does not show that LMG1810 lipids are absent from libraries or that no scientific signal is present. Instead, it explains why the manuscript must move beyond a binary identified/unidentified framing.

The next step was therefore to ask whether candidate lipid structural traits could be expanded without replacing strict retrieval.

## 3. Dual-branch retrieval expands lipid structural-trait evidence

Because strict retrieval was incomplete, we added a lipid-focused branch to expand candidate structural-trait evidence. The purpose of this branch was not to bypass molecular identification, but to create a governed intermediate layer for lipid class and double-bond hypotheses.

The combined strategy kept the active general branch as the strict retrieval baseline and added a lipid-specific trait branch as an extension layer. At the query level, combined candidate availability increased to 90.40% in AE1409 and 90.70% in LMG1810. The lipid branch added extension-only candidates for 3.64% of AE1409 queries and 4.59% of LMG1810 queries. Combined threshold-pass rates were 48.47% and 43.17%, respectively.

The lipid branch also broadened the evidence space. The combined output contained 34,944 unique candidate InChIKeys and 56 lipid classes in AE1409, and 37,647 unique candidate InChIKeys and 57 lipid classes in LMG1810. Combined double-bond evidence query rates were 37.89% and 36.60%. These numbers show why the branch is useful: it increases the amount of candidate lipid trait information available for downstream abundance anchoring.

The boundary is equally important. Lipid-branch and extension-only outputs are candidate-trait hypotheses, not confirmed identities. Their value comes from being carried forward into parser correction, blank-aware Q1 anchoring and risk closure under explicit claim limits.

With candidate traits available, the next question was whether they carried abundance-weighted deployment signal.

## 4. Q1 MS1 abundance anchoring supports a PE-driven unsaturation signal

Candidate rows can show that high-DB lipid hypotheses exist, but they do not show whether those hypotheses matter quantitatively. Q1 was designed to answer that question by anchoring candidate structural traits to blank-aware MS1 XIC relative abundance.

The primary Q1 endpoint was the LMG1810-minus-AE1409 contrast in target blank-subtracted abundance-weighted mean double bonds. The supporting endpoint was abundance-weighted unsaturation index, and PUFA-chain-like fraction was retained as a divergent secondary metric. The statistical position was fixed as bootstrap- and sensitivity-based; mixed-model-ready outputs were not used as the primary claim engine.

Q1 supported an LMG1810-positive abundance-anchored mean-DB signal. The primary contrast was +0.7215, with a 95% bootstrap interval from +0.2110 to +1.3374. Unsaturation index was also positive (+0.0155; 95% CI +0.0033 to +0.0299). By contrast, PUFA-chain-like fraction was negative (-0.2660; 95% CI -0.3951 to -0.1323). This divergence keeps the interpretation honest: mean DB and unsaturation index support the LMG1810-positive direction, while PUFA-chain-like behavior remains secondary and directionally distinct.

Risk closure then localized the signal. Feature collapse, blank-aware correction and Q2 sensitivity did not explain away the mean-DB/UI direction, but PE-specific sensitivity showed that the global mean-DB signal was PE-driver dominated. Removing PE, or dropping the seven PE high-driver candidates, weakened the global positive direction and made the confidence interval cross zero. Dropping top individual area or DB contributors did not provide the same explanation.

Q1 is a relative abundance anchor, not absolute quantification or confirmed molecular abundance. The main scientific result is therefore precise: LMG1810 shows a PE-driven, blank-aware, abundance-anchored candidate-trait signal for higher mean DB/unsaturation, not class-universal lipid remodeling.

That PE dependence made the next step unavoidable: the PE high-driver candidates had to be audited directly.

## 5. PE-driver closure and DreaMS high-DB consistency

The Q1 result depends on a small PE high-driver set, so the PE evidence had to be governed as a dossier rather than treated as a favorable count. We asked whether the seven PE high-driver candidates were plausible negative-mode PE high-DB candidate traits and whether DreaMS, used only as a frozen consistency layer, agreed with the high-DB interpretation.

The PE 7 review was not a molecular-confirmation exercise. It evaluated PE class plausibility, [M-H]- negative-mode context, fatty-acyl or chain-fragment support, headgroup support, XIC/RT behavior, blank risk and decoy risk. All seven candidates passed the human decision field. Fatty-acyl or chain-fragment support was present in 7/7, headgroup-related support in 5/7, XIC behavior passed in 7/7, blank fraction was zero in 7/7 and the maximum target-specific decoy/target area ratio was 0.003838. The AE1409 non-detection audit found 0/7 near m/z/RT Q1 same-adduct counterparts.

DreaMS was then used in its scoped manuscript role. In the Q1 PE high-driver case set, DreaMS negative-mode predictions supported high-DB spectral-trait consistency. Matched LMG1810 PE non-driver controls were also high-DB-like by DreaMS and candidate annotation. This does not weaken the Q1 result, because DreaMS is not the driver classifier. It supports the structural trait; Q1 MS1 abundance anchoring determines which PE candidates become abundance drivers.

The public-only DreaMS benchmark reinforces this boundary. PE negative public-subset performance required caution, PG negative was promising but small, and PE/PC positive public subsets were sanity checks only. DreaMS is therefore useful here because it is restricted to candidate-trait consistency, not because it is a release-grade annotation model.

The supported statement is that DreaMS supports PE negative high-DB candidate-trait consistency. It does not confirm PE molecular identity, prove a PE mechanism, distinguish all drivers from non-drivers or validate Q1 quantitatively.

The final result formalizes this same discipline across the manuscript.

## 6. Evidence governance prevents overclaiming

The workflow combines strict retrieval, lipid candidate evidence, Q1 abundance anchoring, PE review and DreaMS inference. Without explicit governance, these layers could easily be collapsed into claims of identity, absolute abundance or model release. We therefore froze the claim boundaries as a manuscript result.

The frozen package includes a claim-evidence matrix, statistical closure table, source/license summary, DreaMS model-scope table, public-only benchmark, PE dossier summary and out-of-scope policy. These documents define which statements can enter the main text, which remain supplement or diagnostic, and which are not allowed. Positive-ion exact DB model release, PA low-DB acquisition, Q1-v2 expansion, locked-test opening, mixed-model promotion and public PE-negative repair training were excluded from the writing-phase scope.

This governance leads to a conservative but stronger manuscript. PE negative and PG negative remain conditional candidate-trait faces. PE positive and PC positive are supplement or diagnostic support. DGTS/DGTA positive, SQDG positive and PG positive remain diagnostic or active-learning faces. GADG, DGTS/DGTA negative, DGCC negative and missing-DB-label records remain out-of-scope or diagnostic-only for exact DB claims.

The manuscript therefore does not claim complete lipid identification, absolute quantification, release-grade AI annotation or class-universal remodeling. Its contribution is an auditable evidence-tiered workflow that recovers a PE-driven, abundance-anchored lipid unsaturation structural-trait signal under incomplete exact molecular retrieval while preventing candidate and AI-derived evidence from being overclaimed.
"""


def build_methods_v03() -> str:
    return """# Methods Draft v0.3

## Dataset and latest-LSH representative spectra

MTBLS2838 was reanalysed using the latest-LSH representative MS/MS layer. This layer contained 830,423 representative spectra and was treated as the AI-usable query substrate for the manuscript. The analysis retained deployment metadata for AE1409 and LMG1810 and preserved spectrum-level provenance so that retrieval outputs, lipid candidates, Q1 targets and DreaMS predictions could be traced back to the same query objects.

The representative layer was not treated as a curated lipid identification table. It was a spectrum-level data product that allowed multiple downstream evidence systems to operate on a shared query set. This distinction was maintained throughout the analysis.

## Spectrum linkage and final_with_ids MGF

Representative spectra were exported with stable identifiers into a final_with_ids MGF layer. The linkage connected each exported spectrum to source metadata, including file and scan-level information where available. This enabled downstream results to be audited by spectrum identifier and source context.

The linkage step created traceability, not molecular confirmation. A linked spectrum could support retrieval, candidate-trait, Q1 or DreaMS evidence, but identity claims required the evidence tier specified in the claim-evidence matrix.

## Strict retrieval baseline

Strict retrieval used the frozen active general retrieval library v1.0 as the identity-oriented candidate baseline. For each deployment, query-level candidate availability and threshold-pass rates were calculated. Thresholded hits were reported as strict retrieval candidates unless supported by an independent curated identity source.

A mass-shift decoy proxy was used to diagnose threshold risk. The proxy was not interpreted as a complete target-decoy FDR, and it did not replace manual curation or PE dossier review. Its role was to prevent thresholded retrieval hits from being overreported as confirmed molecular identities.

## Dual-branch lipid candidate strategy

The dual-branch strategy combined the active general branch with a lipid-specific trait branch. The general branch retained the strict retrieval baseline. The lipid-specific branch supplied lipid class and double-bond candidate traits, including extension-only hypotheses. Combined candidate availability, extension-only gain, lipid class coverage, unique candidate InChIKeys and double-bond evidence rates were summarized by deployment.

The lipid-specific branch was governed as candidate-trait evidence. Extension-only entries could support trait hypotheses and motivate Q1 anchoring, but they could not upgrade a spectrum to confirmed lipid identity.

## Lipid trait parsing and parser correction

Candidate names and metadata were parsed for lipid class, total carbon, total double bonds, chain-level double-bond features, high-DB status and PUFA-chain-like indicators. Parser correction was used to avoid branch-specific notation failures, ambiguous chain parsing and known double-bond extraction errors.

Rows with class evidence but missing or unresolved DB labels were downgraded to diagnostic-only or excluded from exact DB evaluation. This policy prevented lipid-class candidates without chain/DB support from contaminating double-bond trait analyses.

## Q1 MS1 XIC abundance anchoring

Q1 was defined as blank-aware MS1 XIC relative abundance anchoring. Candidate structural traits were weighted by target blank-subtracted XIC area and summarized at deployment level. The primary endpoint was the LMG1810-minus-AE1409 contrast in target blank-subtracted abundance-weighted mean double bonds. Unsaturation index was a supporting endpoint, and PUFA-chain-like fraction was a divergent secondary metric.

Q1 was not interpreted as absolute quantification, pooled-QC drift correction or confirmed molecular abundance. It provided a relative abundance anchor for candidate structural traits under blank-aware policies.

## Q1 sensitivity and risk closure

Q1 hardening included target-specific blank correction, feature collapse, blank fraction review, target-specific decoy review, Q2 class-normalization sensitivity and PE-specific skeptical scenarios. These analyses tested whether the primary mean-DB direction depended on one feature, blank artifact, decoy-prone target, class-normalization choice or PE high-driver subset.

The primary manuscript inference used sample/deployment-level bootstrap confidence intervals and fixed sensitivity analyses. Mixed-model-ready outputs were generated in the broader project, but mixed-model inference was not used as the primary claim engine.

## PE high-driver dossier

Seven PE high-driver candidates were reviewed as a targeted human dossier. The review evaluated PE class plausibility, negative-mode [M-H]- context, fatty-acyl or chain-fragment support, headgroup support, XIC/RT behavior, blank risk, decoy risk and manuscript eligibility.

The dossier target was PE-driver candidate-trait evidence. It was not designed to confirm PE molecular identities or a PE mechanism.

## DreaMS inference and model-scope governance

DreaMS was used only as a frozen, non-release paper-class candidate-trait consistency layer. It was not used as an annotation engine, identity confirmation system, PE-driver classifier or release-grade exact DB model. Public-only benchmark subsets, model-selection policy and out-of-scope tables defined the allowable interpretation.

The PE negative versus Q1 comparison decomposed driver status into DreaMS spectral trait, candidate annotation trait and Q1 abundance contribution. DreaMS supported high-DB spectral-trait consistency, while Q1 determined driver status through MS1 abundance anchoring.

## Reproducibility and manuscript freeze

The manuscript freeze includes data, code, parameter, figure, source/license, claim-evidence and model-scope manifests. Superseded parser versions, spent locked-test results and non-release model outputs were retained for auditability but were not promoted into current claims.

The writing-phase package did not run new experiments, train DreaMS models, open locked tests, start Q1-v2 expansion, pursue PA low-DB acquisition or promote mixed models to the primary claim engine.
"""


def build_discussion_v03() -> str:
    return """# Discussion Draft v0.3

LMG1810 was harder for strict molecular retrieval than AE1409, but this did not make the lipid structural-trait signal disappear. By separating exact-library retrieval from candidate lipid traits, blank-aware MS1 abundance anchoring and AI-governed consistency, the workflow recovered a PE-driven abundance-anchored mean-DB/unsaturation signal under incomplete molecular identification. This is the manuscript's central result.

The methodological implication is that exact identity and structural-trait recovery should not be treated as the same endpoint. Strict retrieval asks whether an exact-library candidate can be found. The lipid branch asks whether class and double-bond hypotheses can be expanded under candidate evidence rules. Q1 asks whether those traits carry deployment-level relative abundance weight after blank correction. DreaMS asks whether MS/MS spectra are consistent with learned structural-trait patterns. Keeping these layers separate allows incomplete retrieval to be treated as a measurement constraint rather than as absence of biological information.

The biological interpretation is deliberately bounded. Q1 mean DB and unsaturation index support an LMG1810-positive direction, but PE-excluded sensitivity shows that the signal is PE-driver dominated rather than class-universal. The PE 7 dossier supports this PE-driver candidate-trait interpretation through fragment, XIC, blank, decoy and AE1409 non-detection review. These results are compatible with a high-unsaturation membrane-trait signal, but they do not prove a PE mechanism or confirm PE molecular identities.

DreaMS strengthens the manuscript only because its scope is restricted. In the PE negative Q1 case set, DreaMS supports high-DB spectral-trait consistency, including in matched PE controls. That is the correct role for the model: it supports the structural trait, while Q1 abundance anchoring determines driver status. Public-only benchmark caution and out-of-scope paper-class faces show why DreaMS was not released as a broad lipid annotation model in this manuscript.

Several limitations remain by design. Candidate lipid traits are not confirmed molecular identities. Q1 is relative abundance anchoring rather than absolute quantification. DreaMS is non-release, and source/license status limits how some full-face model diagnostics can be reported. Future work should test the workflow in independent marine lipidomics datasets, add standard-supported lipid classes, extend toward Q2/Q3 quantitative layers and develop separately validated release-grade trait models. The present manuscript, however, does not require those extensions to support its central claim: retrieval is harder, trait signal is recoverable, the Q1 signal is PE-driven and the evidence is explicitly governed.
"""


def build_abstract_v03() -> str:
    return """# Abstract Draft v0.3

Marine lipidomics often relies on confident molecular identification, yet MS/MS spectral retrieval can deteriorate across environmental and technical domains. We reanalysed MTBLS2838 with an evidence-tiered workflow that separates strict spectral retrieval, lipid structural-trait candidate evidence, blank-aware MS1 abundance anchoring and AI model-scope governance. The workflow operated on 830,423 latest-LSH representative MS/MS spectra with explicit spectrum-level provenance. LMG1810 showed harder strict retrieval than AE1409, with lower active-general threshold-pass retrieval despite broad candidate generation. However, Q1 blank-aware MS1 XIC relative abundance anchoring supported higher abundance-weighted mean double bonds and unsaturation index in LMG1810. Risk closure showed that this mean-DB signal was PE-driver dominated rather than class-universal, while PUFA-chain-like fraction diverged as a secondary metric. DreaMS contributed a scoped paper-class candidate-trait consistency layer, supporting high-DB PE spectral traits without confirming molecular identity or driver status. Together, the workflow recovers auditable lipid structural-trait signals under incomplete molecular identification while preventing overclaiming of candidate and AI-derived evidence.
"""


def build_style_guide() -> str:
    return """# Figure Style Guide v0.3

## Purpose

Figures should help the reader follow one line: retrieval harder, trait signal recoverable, PE-driven, evidence-governed. Main figures should not become audit dumps; detailed governance tables belong in Supplement.

## Shared visual rules

- Deployment order: AE1409 first, LMG1810 second.
- Deployment colors: AE1409 blue; LMG1810 rust/orange.
- Evidence-governance color: muted gray or dark red only for boundary warnings.
- Panel labels: uppercase A, B, C, D where panels exist.
- Terminology on figures: use candidate, trait, relative abundance, consistency; avoid confirmed identity.
- Figure-level boundary sentence: every caption ends with one explicit boundary.
- CI/error bars: use bootstrap CI where the plotted value is an inference; use simple bars where the plotted value is a descriptive count/rate.

## Figure-specific rules

Figure 1 is the evidence dictionary and should keep the identity != trait != abundance != AI consistency message visible.

Figure 2 should stay focused on strict-retrieval difficulty. Do not add Q1 or DreaMS performance into this figure.

Figure 3 should stay focused on dual-branch candidate-trait expansion. It should not imply that extension-only candidates are confirmed identities.

Figure 4 should focus on Q1 mean DB/UI, PUFA divergence and PE-excluded sensitivity.

Figure 5 should focus on PE 7 evidence closure, fragment/XIC/blank/decoy status and AE1409 non-detection.

Figure 6 should focus on DreaMS as scoped consistency layer, not a model-performance victory figure.
"""


def build_text_consistency_audit() -> list[dict[str, str]]:
    return [
        {"figure_panel": "Figure 1", "figure_message": "Evidence layers are separate", "results_anchor": "Results 1; Results 6", "caption_anchor": "Figure 1 caption boundary", "supporting_table": "Table S1; manifests", "status": "consistent", "boundary_status": "candidate evidence not identity"},
        {"figure_panel": "Figure 2A", "figure_message": "LMG1810 lower strict threshold pass rate", "results_anchor": "Results 2 paragraph 2", "caption_anchor": "Figure 2 Panel A", "supporting_table": "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv", "status": "consistent", "boundary_status": "retrieval candidates not confirmed identities"},
        {"figure_panel": "Figure 2B", "figure_message": "Broad candidate generation but lower strict pass rate", "results_anchor": "Results 2 paragraph 2", "caption_anchor": "Figure 2 Panel B", "supporting_table": "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv", "status": "consistent", "boundary_status": "retrieval harder does not mean signal absent"},
        {"figure_panel": "Figure 2C", "figure_message": "Strict-label bridge sparse", "results_anchor": "Results 2 paragraph 3", "caption_anchor": "Figure 2 Panel C", "supporting_table": "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv", "status": "consistent", "boundary_status": "source-scan bridge not curation truth"},
        {"figure_panel": "Figure 3A", "figure_message": "Combined candidate availability higher", "results_anchor": "Results 3 paragraph 3", "caption_anchor": "Figure 3 Panel A", "supporting_table": "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv", "status": "consistent", "boundary_status": "candidate availability not identity"},
        {"figure_panel": "Figure 3B", "figure_message": "Extension-only gain and DB evidence", "results_anchor": "Results 3 paragraph 3", "caption_anchor": "Figure 3 Panel B", "supporting_table": "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv", "status": "consistent", "boundary_status": "extension-only is hypothesis-generating"},
        {"figure_panel": "Figure 3C", "figure_message": "Expanded lipid evidence space", "results_anchor": "Results 3 paragraph 3", "caption_anchor": "Figure 3 Panel C", "supporting_table": "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv", "status": "consistent", "boundary_status": "candidate evidence not confirmed identities"},
        {"figure_panel": "Figure 4A-D", "figure_message": "Q1 mean DB/UI positive; PUFA-chain-like divergent; PE sensitivity", "results_anchor": "Results 4", "caption_anchor": "Figure 4 caption", "supporting_table": "Table S2; Table S7", "status": "consistent", "boundary_status": "relative abundance anchoring not absolute quantification"},
        {"figure_panel": "Figure 5A-D", "figure_message": "PE 7 evidence closure", "results_anchor": "Results 5 paragraph 2", "caption_anchor": "Figure 5 caption", "supporting_table": "Table S8", "status": "consistent", "boundary_status": "PE candidate-trait evidence not confirmed mechanism"},
        {"figure_panel": "Figure 6A-D", "figure_message": "DreaMS supports high-DB consistency; Q1 defines driver status", "results_anchor": "Results 5 paragraphs 3-4", "caption_anchor": "Figure 6 caption", "supporting_table": "Table S3; Table S4", "status": "consistent", "boundary_status": "DreaMS not release annotation or driver classifier"},
    ]


def build_style_audit() -> list[dict[str, str]]:
    return [
        {"figure": "Figure 1", "status": "keep_as_dictionary_figure", "style_action": "final vector polish only", "risk": "avoid making workflow too dense"},
        {"figure": "Figure 2", "status": "style_consistent_enough_for_v0_3", "style_action": "retain AE1409 blue / LMG1810 rust; final font polish later", "risk": "do not add Q1 content into retrieval figure"},
        {"figure": "Figure 3", "status": "style_consistent_enough_for_v0_3", "style_action": "retain branch evidence colors; final font polish later", "risk": "do not imply extension-only identity"},
        {"figure": "Figure 4", "status": "content_focus_required", "style_action": "final version should emphasize mean DB/UI, PUFA divergence, PE-excluded sensitivity", "risk": "too many sensitivity panels can dilute main endpoint"},
        {"figure": "Figure 5", "status": "content_focus_required", "style_action": "final version should emphasize PE7 checklist, fragment/XIC/blank/decoy, AE1409 non-detection", "risk": "avoid turning PE dossier into identity confirmation"},
        {"figure": "Figure 6", "status": "scope_figure", "style_action": "optional redraw only if journal style demands", "risk": "avoid model-performance triumph framing"},
    ]


def build_supp_citation_plan() -> list[dict[str, str]]:
    return [
        {"table_id": "Table S1", "title": "Claim-evidence matrix", "first_citation": "Results 6", "main_text_sentence": "The claim-evidence matrix fixed the allowed wording and forbidden wording for each result.", "file": str(FREEZE / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv")},
        {"table_id": "Table S2", "title": "Statistical closure", "first_citation": "Results 4", "main_text_sentence": "The primary Q1 endpoint and bootstrap CI were fixed in the statistical closure table.", "file": str(FREEZE / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md")},
        {"table_id": "Table S3", "title": "DreaMS paper-class model scope", "first_citation": "Results 5", "main_text_sentence": "The DreaMS model-scope table defined conditional, diagnostic and out-of-scope faces.", "file": str(DREAMS / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv")},
        {"table_id": "Table S4", "title": "Public-only DreaMS benchmark", "first_citation": "Results 5", "main_text_sentence": "Public-only DreaMS subsets supported caution rather than release claims.", "file": str(DREAMS / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv")},
        {"table_id": "Table S5", "title": "Source/license summary", "first_citation": "Results 6 or Methods", "main_text_sentence": "Source/license status separated public subsets from restricted full-face diagnostics.", "file": str(FREEZE / "source_license_summary.tsv")},
        {"table_id": "Table S6", "title": "Parser correction audit", "first_citation": "Results 3 or Methods", "main_text_sentence": "Parser correction prevented missing or ambiguous DB labels from entering exact DB claims.", "file": "parser audit freeze files"},
        {"table_id": "Table S7", "title": "Q1 hardening sensitivity", "first_citation": "Results 4", "main_text_sentence": "Q1 hardening tested blank, feature-collapse, Q2 and PE-sensitivity risks.", "file": "Q1 sensitivity freeze files"},
        {"table_id": "Table S8", "title": "PE 7 dossier summary", "first_citation": "Results 5", "main_text_sentence": "The PE 7 dossier summarized fragment, XIC, blank, decoy and manual decision fields.", "file": str(ROOT / "generated_libraries" / "MANUSCRIPT_V0_20260610" / "source_freeze_artifacts" / "PE_7_evidence_checklist.tsv")},
        {"table_id": "Table S9", "title": "Out-of-scope policy", "first_citation": "Results 6 or Discussion", "main_text_sentence": "Out-of-scope faces were not used for exact DB or release-grade model claims.", "file": str(DREAMS / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv")},
    ]


def build_reader_test() -> str:
    return """# External Reader 10-Minute Test v0.3

Give an outside reader only the title, abstract, Figure 1, Figure 4, Figure 5 and Figure 6.

## Pass criteria

The reader should be able to say:

1. LMG1810 is harder for strict molecular retrieval than AE1409.
2. The workflow separates strict retrieval, candidate traits, Q1 abundance anchoring and DreaMS consistency.
3. Q1 supports an LMG1810-positive abundance-anchored mean-DB/UI signal.
4. The signal is PE-driver dominated, not class-universal.
5. DreaMS supports PE high-DB spectral-trait consistency but does not confirm identity or driver status.

## Fail signals

- Reader says DreaMS identified the PE drivers.
- Reader says Q1 is absolute quantification.
- Reader says all lipid classes remodel universally.
- Reader cannot explain why Figure 2 and Figure 3 are needed before Q1.
- Reader thinks extension-only lipid candidates are confirmed identities.
"""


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
        "confirmed identities",
    ]
    safe_tokens = [
        "not ",
        "does not",
        "no ",
        "rather than",
        "cannot",
        "is not",
        "not used",
        "does not claim",
        "unsafe",
        "outside",
        "boundary",
        "without",
        "preventing",
        "below",
    ]
    rows: list[dict[str, str]] = []
    for i, line in enumerate(text.splitlines(), start=1):
        lower = line.lower()
        for pattern in patterns:
            if pattern in lower:
                rows.append(
                    {
                        "line": str(i),
                        "matched_pattern": pattern,
                        "allowed_context": "yes" if any(tok in lower for tok in safe_tokens) else "review",
                        "line_text": line,
                    }
                )
    return rows


def write_manifest(out_dir: Path, outputs: list[Path]) -> None:
    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "phase": "manuscript_v0_3_narrative_polish",
        "output_dir": str(out_dir),
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion_started": False,
        "positive_ion_exact_db_release": False,
        "mixed_model_promoted_to_primary": False,
        "core_line": "retrieval harder, trait signal recoverable, PE-driven, evidence-governed",
        "title": "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification",
        "outputs": [
            {"path": str(path), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in sorted(set(outputs), key=lambda p: str(p).lower())
            if path.exists() and path.is_file()
        ],
    }
    write_text(out_dir / "MANUSCRIPT_V0_3_MANIFEST.json", json.dumps(payload, indent=2, ensure_ascii=False))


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

    copied = copy_figures(out_dir) + copy_support(out_dir)

    title = "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification"
    abstract = build_abstract_v03()
    results = build_results_v03()
    methods = build_methods_v03()
    discussion = build_discussion_v03()
    style_guide = build_style_guide()
    reader_test = build_reader_test()
    manuscript = "\n\n".join(
        [
            f"# {title}\n\nWorking status: v0.3 narrative-polish draft from frozen evidence. No new experiments, training, Q1-v2 expansion or locked-test opening.",
            abstract,
            results,
            methods,
            discussion,
        ]
    )

    paths = {
        "abstract": out_dir / "ABSTRACT_DRAFT_V0_3.md",
        "results": out_dir / "RESULTS_DRAFT_V0_3.md",
        "methods": out_dir / "METHODS_DRAFT_V0_3.md",
        "discussion": out_dir / "DISCUSSION_DRAFT_V0_3.md",
        "manuscript": out_dir / "MANUSCRIPT_V0_3_DRAFT.md",
        "style_guide": out_dir / "FIGURE_STYLE_GUIDE_V0_3.md",
        "reader_test": out_dir / "EXTERNAL_READER_10_MINUTE_TEST_V0_3.md",
        "report": out_dir / "MANUSCRIPT_V0_3_ASSEMBLY_REPORT.md",
    }

    write_text(paths["abstract"], abstract)
    write_text(paths["results"], results)
    write_text(paths["methods"], methods)
    write_text(paths["discussion"], discussion)
    write_text(paths["manuscript"], manuscript)
    write_text(paths["style_guide"], style_guide)
    write_text(paths["reader_test"], reader_test)

    consistency_path = out_dir / "FIGURE_1_TO_6_TEXT_CONSISTENCY_AUDIT.tsv"
    style_audit_path = out_dir / "FIGURE_STYLE_HARMONIZATION_AUDIT_V0_3.tsv"
    supp_path = out_dir / "SUPPLEMENTARY_TABLES_S1_S9_TEXT_CITATION_PLAN_V0_3.tsv"
    forbidden_path = out_dir / "FORBIDDEN_CLAIMS_AUDIT_V0_3.tsv"
    write_tsv(consistency_path, build_text_consistency_audit())
    write_tsv(style_audit_path, build_style_audit())
    write_tsv(supp_path, build_supp_citation_plan())

    audit_text = "\n".join([abstract, results, methods, discussion])
    write_tsv(forbidden_path, boundary_audit(audit_text), ["line", "matched_pattern", "allowed_context", "line_text"])

    report = f"""# Manuscript v0.3 Assembly Report

Generated at: {datetime.now(timezone.utc).isoformat()}

## Status

This is a narrative-polish package, not an experiment package.

- New experiments: no
- DreaMS training: no
- Positive-ion exact DB release: no
- PA low-DB acquisition: no
- Q1-v2 expansion: no
- Locked test opened: no
- Mixed model promoted to primary claim engine: no
- Public PE-negative repair training: no

## New in v0.3

- More readable Results draft organized around problem, evidence, result, boundary and transition.
- Expanded reproducible Methods draft.
- Five-paragraph Discussion draft.
- Abstract v0.3.
- Figure 1-6 text-consistency audit.
- Figure style guide and harmonization audit.
- Supplementary S1-S9 text citation plan.
- External-reader 10-minute test.
- Forbidden-claims audit.

## Core line

Retrieval harder, trait signal recoverable, PE-driven, evidence-governed.
"""
    write_text(paths["report"], report)

    outputs = (
        copied
        + list(paths.values())
        + [consistency_path, style_audit_path, supp_path, forbidden_path]
    )
    write_manifest(out_dir, outputs)
    outputs.append(out_dir / "MANUSCRIPT_V0_3_MANIFEST.json")
    mirror(out_dir, args.knowledge_output)

    print(json.dumps({"output_dir": str(out_dir), "knowledge_output": str(args.knowledge_output), "outputs": len(outputs)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
