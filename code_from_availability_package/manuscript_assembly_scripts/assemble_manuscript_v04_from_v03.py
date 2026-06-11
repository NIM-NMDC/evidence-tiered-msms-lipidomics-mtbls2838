#!/usr/bin/env python
"""Build manuscript v0.4 pre-submission polishing package.

This script performs language de-noising and pre-submission structuring from
the v0.3 writing package. It does not add experiments, train models, open
locked tests, or change claim boundaries.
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
V03 = ROOT / "generated_libraries" / "MANUSCRIPT_V0_3_20260610"
FREEZE = ROOT / "generated_libraries" / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_20260610"
DREAMS = (
    ROOT
    / "generated_libraries"
    / "paper_class_scope_hardening_v1_20260609"
    / "DREAMS_PAPER_INTEGRATION_FREEZE_V1"
)
OUT = ROOT / "generated_libraries" / "MANUSCRIPT_V0_4_20260610"
KNOWLEDGE_OUT = PROJECT / "knowledge" / "MANUSCRIPT_V0_4_20260610"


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


def copy_tree_files(src_dir: Path, dst_dir: Path, suffixes: set[str] | None = None) -> list[Path]:
    copied: list[Path] = []
    dst_dir.mkdir(parents=True, exist_ok=True)
    for src in sorted(src_dir.glob("*")):
        if not src.is_file():
            continue
        if suffixes is not None and src.suffix.lower() not in suffixes:
            continue
        dst = dst_dir / src.name
        shutil.copy2(src, dst)
        copied.append(dst)
    return copied


def build_results_v04() -> str:
    return """# Results Draft v0.4

## 1. An auditable latest-LSH query layer separates spectra from evidence claims

Environmental MS/MS analyses can be distorted when spectra, candidate labels and model outputs are treated as interchangeable. We therefore represented MTBLS2838 as an auditable latest-LSH query layer before performing retrieval or trait analysis.

The layer contained 830,423 representative MS/MS spectra with stable identifiers, deployment metadata and MGF-exportable records. The same spectra could then be evaluated by strict retrieval, lipid candidate parsing, Q1 abundance anchoring and DreaMS inference without allowing any one output to become ground truth. This design preserved the distinction between a query spectrum, a candidate lipid trait, an abundance-weighted signal and a model consistency score.

This evidence separation is the basis for the rest of the manuscript. It allows each downstream result to be interpreted at the level it supports: strict retrieval as exact-library candidate evidence, lipid branch results as candidate structural traits, Q1 as relative abundance anchoring and DreaMS as scoped spectral-trait consistency.

Thus, the first result is not a lipid-identification claim. It establishes an auditable substrate for asking why exact retrieval is incomplete and whether structural-trait signal remains recoverable.

## 2. LMG1810 is a harder strict-retrieval domain

Strict retrieval was used to determine whether LMG1810 was more difficult for exact-library candidate matching than AE1409. This comparison addresses the first methodological obstacle: a deployment can have meaningful lipid trait signal even when exact molecular retrieval is weaker.

Using the active general retrieval library v1.0, AE1409 contributed 62,597 query spectra and LMG1810 contributed 135,895. Candidate generation remained broad in both deployments, with active-general candidate availability of 86.77% in AE1409 and 86.11% in LMG1810. The stricter threshold-pass rate was nevertheless lower in LMG1810: 37.18% compared with 43.75% in AE1409. A mass-shift decoy proxy remained high in both deployments, indicating that thresholded hits should be treated as candidate retrieval evidence rather than confirmed identity.

The latest-LSH strict-label bridge was also sparse, with 572 source-scan strict-label matches versus 197,920 rows without that bridge. These observations show that the strict evidence layer is incomplete and harder in LMG1810.

The conclusion is narrow but important: lower strict retrieval in LMG1810 does not mean lipid trait signal is absent. It means that candidate structural traits must be recovered under a separate evidence tier.

## 3. A lipid-focused branch expands candidate structural-trait evidence

The next question was whether a lipid-focused branch could expand structural-trait evidence without replacing strict retrieval. The branch was designed to add candidate lipid class and double-bond hypotheses, not to convert unresolved spectra into confirmed identifications.

The combined strategy retained the active general branch as the strict retrieval baseline and added a lipid-specific trait branch. Combined candidate availability reached 90.40% in AE1409 and 90.70% in LMG1810. The lipid branch added extension-only candidates for 3.64% of AE1409 queries and 4.59% of LMG1810 queries, while combined threshold-pass rates were 48.47% and 43.17%, respectively.

The branch also expanded the lipid evidence space. The combined output contained 34,944 unique candidate InChIKeys and 56 lipid classes in AE1409, and 37,647 candidate InChIKeys and 57 lipid classes in LMG1810. Combined double-bond evidence query rates were 37.89% and 36.60%.

This branch therefore supplies the manuscript's candidate-trait layer. Its outputs are useful because they can be parsed, checked and abundance-weighted; they are not molecular truth by themselves.

## 4. Q1 abundance anchoring recovers a PE-driven unsaturation signal

Candidate rows alone cannot show whether high-DB lipid hypotheses carry deployment-level weight. Q1 addressed this by anchoring candidate structural traits to blank-aware MS1 XIC relative abundance.

The primary endpoint was the LMG1810-minus-AE1409 contrast in target blank-subtracted abundance-weighted mean double bonds. The supporting endpoint was abundance-weighted unsaturation index, and PUFA-chain-like fraction was retained as a divergent secondary metric. The primary inference used bootstrap and sensitivity analyses rather than a mixed model as the claim engine.

Q1 supported an LMG1810-positive mean-DB direction. The primary contrast was +0.7215, with a 95% bootstrap interval from +0.2110 to +1.3374. Unsaturation index was also positive (+0.0155; 95% CI +0.0033 to +0.0299). PUFA-chain-like fraction moved in the opposite direction (-0.2660; 95% CI -0.3951 to -0.1323), showing that not all unsaturation-related summaries behave identically.

Sensitivity analyses localized the result. Feature collapse, blank-aware correction and Q2 sensitivity did not explain away the positive mean-DB/UI direction, whereas PE-specific sensitivity showed that the global mean-DB signal was PE-driver dominated. Removing PE, or dropping the seven PE high-driver candidates, weakened the global positive direction and made the confidence interval cross zero.

Q1 therefore supports a PE-driven, blank-aware, relative abundance-anchored candidate-trait signal for higher mean DB/unsaturation in LMG1810. It does not establish absolute quantification, confirmed molecular abundance or class-universal remodeling.

## 5. PE evidence closure and DreaMS support high-DB trait consistency

Because the Q1 signal was PE-driver dominated, the seven PE high-driver candidates were reviewed directly. The review asked whether they were plausible negative-mode PE high-DB candidate traits and whether a scoped DreaMS consistency layer agreed with that interpretation.

The PE dossier supported the candidate-trait interpretation. All seven candidates passed the human decision field. Fatty-acyl or chain-fragment support was present in 7/7, headgroup-related support in 5/7, XIC behavior passed in 7/7, blank fraction was zero in 7/7 and the maximum target-specific decoy/target area ratio was 0.003838. The AE1409 non-detection audit found 0/7 near m/z/RT Q1 same-adduct counterparts.

DreaMS was interpreted only as a scoped paper-class consistency layer. In the Q1 PE high-driver case set, DreaMS negative-mode predictions supported high-DB spectral-trait consistency. Matched LMG1810 PE non-driver controls were also high-DB-like by DreaMS and candidate annotation. This pattern clarifies, rather than weakens, the evidence hierarchy: DreaMS supports the PE high-DB structural trait; Q1 abundance anchoring determines which PE candidates act as drivers.

Public-only DreaMS benchmarks further support caution. PE negative public-subset performance did not justify release-grade annotation claims, PG negative was promising but small, and positive PE/PC subsets were sanity checks only. DreaMS therefore contributes scoped PE high-DB consistency, not molecular identity confirmation or driver classification.

## 6. Evidence governance limits overclaiming

The final result is the evidence boundary itself. The workflow combines retrieval, lipid candidate traits, Q1 abundance anchoring, PE dossier review and DreaMS predictions. These layers support different statements and should not be collapsed into a single identification claim.

The manuscript therefore uses prespecified claim boundaries and evidence tiers. Strict retrieval remains candidate evidence unless curated. Lipid branch and extension-only outputs remain candidate-trait hypotheses. Q1 remains relative abundance anchoring. DreaMS remains a scoped consistency layer. Faces without sufficient external evidence remain diagnostic or out-of-scope.

This conservative structure prevents the central result from being overstated. The manuscript does not claim complete lipid identification, absolute quantification, release-grade AI annotation or class-universal remodeling. It shows that a PE-driven, abundance-anchored lipid unsaturation structural-trait signal can be recovered under incomplete exact retrieval while preserving evidence boundaries.
"""


def build_methods_v04() -> str:
    return """# Methods Draft v0.4

## Dataset and latest-LSH representative spectra

MTBLS2838 was analysed through the latest-LSH representative MS/MS layer. The layer contained 830,423 representative spectra and served as the common query substrate for retrieval, lipid candidate parsing, abundance anchoring and DreaMS inference. Deployment metadata were retained for AE1409 and LMG1810.

This layer was treated as a spectrum-level data product, not as a curated lipid identification table. Each downstream evidence system operated on the same query layer while preserving its own claim boundary.

## Spectrum identifiers and MGF linkage

Representative spectra were exported with stable identifiers into a final_with_ids MGF layer. The linkage connected exported spectra to source metadata, including file and scan information where available. This enabled candidate retrieval, lipid branch output, Q1 targets and DreaMS predictions to be traced back to the same query object.

The linkage step provided provenance. It did not confirm molecular identity.

## Strict retrieval

Strict retrieval used the active general retrieval library v1.0. For each deployment, query-level candidate availability and threshold-pass rates were calculated. A mass-shift decoy proxy was used to diagnose threshold risk. The proxy was interpreted as a risk diagnostic rather than as a complete target-decoy FDR.

Thresholded strict retrieval hits were reported as exact-library candidates unless supported by an independent curated source.

## Dual-branch lipid candidate evidence

The dual-branch strategy combined the active general retrieval branch with a lipid-specific trait branch. The general branch preserved the strict retrieval baseline. The lipid branch supplied candidate lipid class and double-bond traits, including extension-only hypotheses. Combined candidate availability, extension-only gain, lipid class coverage, unique candidate InChIKeys and DB evidence rates were summarized by deployment.

Lipid-branch outputs were interpreted as candidate-trait evidence. They were not treated as confirmed molecular identities.

## Lipid trait parsing

Candidate names and metadata were parsed for lipid class, total carbon, total double bonds, chain-level double-bond features, high-DB status and PUFA-chain-like indicators. Parser correction rules were used to avoid ambiguous chain notation, missing DB labels and branch-specific notation errors.

Records with unresolved chain or DB labels were downgraded to diagnostic-only or excluded from exact DB evaluation.

## Q1 abundance anchoring

Q1 was defined as blank-aware MS1 XIC relative abundance anchoring. Candidate structural traits were weighted by target blank-subtracted XIC area and summarized at deployment level. The primary endpoint was target blank-subtracted abundance-weighted mean double bonds for LMG1810 versus AE1409. Unsaturation index was a supporting endpoint, and PUFA-chain-like fraction was retained as a divergent secondary metric.

Q1 was not interpreted as absolute quantification, pooled-QC drift correction or confirmed molecular abundance.

## Q1 risk closure

Q1 hardening included target-specific blank correction, feature collapse, blank fraction review, target-specific decoy review, Q2 class-normalization sensitivity and PE-specific skeptical scenarios. These analyses tested whether the primary mean-DB direction depended on a single feature, blank artifact, decoy-prone target, class-normalization choice or PE high-driver subset.

Deployment contrasts were summarized using sample/deployment-level bootstrap confidence intervals and fixed sensitivity analyses. Mixed-model-ready outputs existed but were not used as the primary manuscript inference.

## PE high-driver dossier

Seven PE high-driver candidates were reviewed as a targeted dossier. The review evaluated PE class plausibility, negative-mode [M-H]- context, fatty-acyl or chain-fragment support, headgroup support, XIC/RT behavior, blank risk, decoy risk and manuscript eligibility.

The review target was PE-driver candidate-trait evidence, not molecular identity confirmation.

## DreaMS paper-class consistency layer

DreaMS was used only as a non-release paper-class candidate-trait consistency layer. It was not used as an annotation engine, identity confirmation system, PE-driver classifier or release-grade exact DB model. Public-only benchmark subsets and model-scope tables defined the allowable interpretation.

The PE negative comparison decomposed driver status into DreaMS spectral trait, candidate annotation trait and Q1 abundance contribution.

## Reproducibility and source governance

Data, code, parameter, figure, source/license, claim-evidence and model-scope manifests were retained for reproducibility. Public-only subsets and restricted full-face diagnostics were separated where source/license status required caution. Superseded parser outputs and non-release model artifacts were kept traceable but were not promoted into manuscript claims.
"""


def build_discussion_v04() -> str:
    return """# Discussion Draft v0.4

LMG1810 was harder for strict molecular retrieval than AE1409, but the lipid structural-trait signal was not lost. By separating exact-library retrieval from candidate lipid traits, blank-aware MS1 abundance anchoring and scoped AI consistency, the workflow recovered a PE-driven abundance-anchored mean-DB/unsaturation signal under incomplete molecular identification.

This separation is the methodological contribution. Strict retrieval asks whether an exact-library candidate can be found. The lipid branch asks whether class and double-bond hypotheses can be expanded under candidate evidence rules. Q1 asks whether those traits carry relative abundance weight after blank correction. DreaMS asks whether spectra are consistent with learned high-DB trait patterns. Keeping these layers separate turns incomplete retrieval into a governed measurement constraint rather than a reason to discard the structural-trait signal.

The biological interpretation is intentionally bounded. Q1 mean DB and unsaturation index support an LMG1810-positive direction, but PE-excluded sensitivity shows that the signal is PE-driver dominated rather than class-universal. The PE 7 dossier supports this PE-driver candidate-trait interpretation through fragment, XIC, blank, decoy and AE1409 non-detection review. These results are compatible with a high-unsaturation membrane-trait signal, but they do not prove a PE mechanism or confirm PE molecular identities.

DreaMS contributes only within this scoped interpretation. In the PE negative Q1 case set, DreaMS supports high-DB spectral-trait consistency, including in matched PE controls. This is why DreaMS should not be read as a driver classifier: it supports the structural trait, while Q1 abundance anchoring determines driver status. Public-only benchmark caution and out-of-scope paper-class faces further argue against treating DreaMS as a broad lipid annotation model here.

The limitations follow from the evidence design. Candidate lipid traits are not confirmed molecular identities. Q1 is relative abundance anchoring rather than absolute quantification. DreaMS is non-release, and source/license status constrains how some full-face diagnostics can be shared. Future work should test the workflow in independent marine lipidomics datasets, add standard-supported lipid classes, extend toward Q2/Q3 quantitative layers and develop separately validated trait models. Those extensions would strengthen the framework, but they are not required for the present claim: retrieval is harder, trait signal is recoverable, the signal is PE-driven and the evidence is governed.
"""


def build_abstract_v04() -> str:
    return """# Abstract Draft v0.4

Marine lipidomics often depends on confident molecular identification, yet MS/MS retrieval can weaken across environmental domains. We reanalysed MTBLS2838 with an evidence-tiered workflow that separates strict spectral retrieval, lipid structural-trait candidate evidence, blank-aware MS1 abundance anchoring and scoped AI consistency. The workflow used 830,423 latest-LSH representative MS/MS spectra with spectrum-level provenance. LMG1810 showed harder strict retrieval than AE1409, with lower active-general threshold-pass retrieval despite broad candidate generation. Nevertheless, Q1 MS1 XIC relative abundance anchoring supported higher abundance-weighted mean double bonds and unsaturation index in LMG1810. Risk closure showed that the mean-DB signal was PE-driver dominated rather than class-universal, while PUFA-chain-like fraction diverged as a secondary metric. DreaMS provided a scoped paper-class consistency layer, supporting high-DB PE spectral traits without confirming molecular identity or driver status. This framework recovers auditable lipid structural-trait signals under incomplete molecular identification while preventing overclaiming of candidate and AI-derived evidence.
"""


def build_intro_v04() -> str:
    return """# Introduction Draft v0.4

Marine lipidomes encode structural traits that are relevant to environmental adaptation, including chain length, double-bond content and lipid class composition. In MS/MS-based lipidomics, however, these traits are often accessed through molecular identification workflows whose performance depends on spectral libraries, ion mode, adduct behavior and domain similarity between query spectra and reference data. The result is a familiar tension: the samples that are biologically interesting can also be the samples in which exact molecular retrieval is incomplete.

One response is to restrict analysis to confidently identified molecules. That strategy is safe, but it can discard structural-trait information that is present below the level of confirmed identity. Another response is to accept broader candidate lists, but that risks converting weak candidate evidence into unsupported molecular claims. A useful workflow must therefore separate evidence layers: exact-library retrieval, candidate lipid structural traits, abundance weighting and model-derived consistency should answer different questions.

Here we reanalysed MTBLS2838 with that evidence separation as the organizing principle. The analysis begins with an auditable latest-LSH MS/MS query layer, then evaluates strict retrieval difficulty, lipid-focused candidate-trait expansion, Q1 blank-aware MS1 abundance anchoring and DreaMS candidate-trait consistency. The workflow is designed to recover lipid structural-trait signal while preserving the boundary between candidate evidence and confirmed molecular identity.

The main result is that LMG1810 is a harder strict-retrieval domain than AE1409, yet Q1 abundance anchoring recovers an LMG1810-positive mean-DB/unsaturation signal. Risk closure shows that the signal is PE-driver dominated rather than class-universal. DreaMS supports PE high-DB spectral-trait consistency, but remains a scoped consistency layer, not a release-grade annotation model or driver classifier.
"""


def build_captions_v04() -> str:
    return """# Figure Captions v0.4

## Figure 1. Evidence-tiered MS/MS lipid structural-trait workflow.
The workflow begins with 830,423 latest-LSH representative MS/MS spectra and separates strict retrieval, lipid candidate-trait expansion, Q1 MS1 abundance anchoring, PE-driver closure, DreaMS consistency and claim governance. The figure functions as the evidence dictionary for the manuscript. Boundary: identity, candidate trait, relative abundance and AI consistency are distinct evidence layers.

## Figure 2. LMG1810 is a harder strict-retrieval domain.
Panel A compares active-general target threshold pass rates with mass-shift decoy proxy rates. Panel B shows that broad candidate generation coexists with lower strict threshold-pass retrieval in LMG1810. Panel C shows the sparse source-scan strict-label bridge. Panel D states the interpretation boundary. Boundary: retrieval harder does not mean signal absent, and strict retrieval hits remain candidate evidence.

## Figure 3. A lipid-focused branch expands candidate-trait evidence.
Panel A compares candidate availability across the general branch, lipid branch and combined strategy. Panel B shows extension-only gain and combined DB-trait evidence. Panel C summarizes lipid class coverage, unique candidate InChIKeys and DB evidence rows. Panel D maps the evidence tiers. Boundary: lipid-branch and extension-only outputs are candidate-trait hypotheses, not confirmed identities.

## Figure 4. Q1 abundance anchoring supports a PE-driven unsaturation signal.
Panels summarize the Q1 deployment contrast for abundance-weighted mean DB, unsaturation index and PUFA-chain-like fraction, together with sensitivity behavior. Mean DB and unsaturation index support an LMG1810-positive direction, whereas PUFA-chain-like fraction diverges. PE-specific sensitivity localizes the signal to PE drivers. Boundary: Q1 is relative abundance anchoring, not absolute quantification.

## Figure 5. PE-driver evidence closure.
Panels summarize the PE 7 evidence checklist, fragment support, XIC/blank/decoy status, PE sensitivity and AE1409 non-detection. The seven PE high-driver candidates support a PE-driven candidate-trait interpretation. Boundary: the PE dossier does not confirm PE molecular identities or a PE mechanism.

## Figure 6. DreaMS supports PE high-DB consistency under scope governance.
Panels decompose PE driver status into DreaMS spectral trait, candidate annotation trait and Q1 abundance contribution, and summarize public-only model-scope caution. Q1 PE drivers and matched PE controls are high-DB-like by DreaMS and candidate annotation. Boundary: DreaMS supports structural-trait consistency; Q1 abundance anchoring determines driver status.
"""


def build_figure_final_qc() -> list[dict[str, str]]:
    return [
        {"figure": "Figure 1", "visual_consistency": "pass_draft", "number_consistency": "not_numeric_schematic", "caption_boundary": "pass", "panel_label": "not_applicable", "source_table": "manuscript workflow manifests", "supplement_link": "Table S1; manifests", "v0_4_action": "final vector polish only"},
        {"figure": "Figure 2", "visual_consistency": "pass_draft", "number_consistency": "pass_v0_2_audit", "caption_boundary": "pass", "panel_label": "A-D present", "source_table": "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv", "supplement_link": "Table S1", "v0_4_action": "ready for reader test"},
        {"figure": "Figure 3", "visual_consistency": "pass_draft", "number_consistency": "pass_v0_2_audit", "caption_boundary": "pass", "panel_label": "A-D present", "source_table": "FIGURE_2_3_NUMBER_SOURCE_AUDIT.tsv", "supplement_link": "Table S6", "v0_4_action": "ready for reader test"},
        {"figure": "Figure 4", "visual_consistency": "needs_final_polish", "number_consistency": "consistent_with_statistical_closure", "caption_boundary": "pass", "panel_label": "draft panels", "source_table": "Table S2; Q1 sensitivity", "supplement_link": "Table S2; Table S7", "v0_4_action": "focus final version on mean DB/UI, PUFA divergence, PE sensitivity"},
        {"figure": "Figure 5", "visual_consistency": "needs_final_polish", "number_consistency": "consistent_with_PE7_dossier", "caption_boundary": "pass", "panel_label": "draft panels", "source_table": "PE_7_evidence_checklist.tsv; PE audit tables", "supplement_link": "Table S8", "v0_4_action": "focus final version on checklist, fragment/XIC/blank/decoy, AE1409 non-detection"},
        {"figure": "Figure 6", "visual_consistency": "pass_scope_figure", "number_consistency": "consistent_with_DreaMS_freeze", "caption_boundary": "pass", "panel_label": "source panels", "source_table": "DreaMS paper integration freeze", "supplement_link": "Table S3; Table S4", "v0_4_action": "avoid model-performance framing"},
    ]


def build_natcomms_structure() -> str:
    return """# Nature Communications Structure Draft v0.4

## Title
Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification

## Abstract
Use `ABSTRACT_DRAFT_V0_4.md` as the 150-200 word target. Keep DreaMS in the final governance sentence, not as the central discovery.

## Introduction
Target 900-1200 words. Use `INTRODUCTION_DRAFT_V0_4.md` as the starting scaffold:
1. Marine lipid structural traits matter.
2. Exact MS/MS retrieval can be incomplete across environmental domains.
3. Candidate traits can be useful but require evidence boundaries.
4. This manuscript separates retrieval, candidate traits, Q1 anchoring and DreaMS consistency.

## Results
Six sections:
1. Auditable latest-LSH query layer.
2. LMG1810 strict retrieval harder.
3. Lipid-focused branch expands candidate-trait evidence.
4. Q1 abundance anchoring recovers PE-driven unsaturation signal.
5. PE evidence closure and DreaMS high-DB consistency.
6. Evidence governance limits overclaiming.

## Discussion
Use five paragraphs:
1. Main finding.
2. Methodological separation of evidence layers.
3. PE-driver biological interpretation and boundary.
4. DreaMS role and limitation.
5. Limitations and future work.

## Methods
Use `METHODS_DRAFT_V0_4.md`; expand with exact software commands/paths only in Supplement or code availability if journal word limits require.

## Data availability
Reference MTBLS2838, generated freeze manifests and public/restricted source caveats.

## Code availability
Reference reproducible scripts and generated manifests.

## Supplementary information
Use S1-S9 citation plan and include figure-number/source audit as a governance supplement if space allows.
"""


def build_defensive_paragraphs() -> str:
    return """# Reviewer-Response Defensive Paragraphs v0.4

## Candidate evidence is not confirmed identity
We intentionally separate candidate-trait evidence from confirmed molecular identification. Strict retrieval and lipid-branch outputs are treated as candidate evidence unless independently curated. This prevents extension-only lipid candidates or DreaMS outputs from being promoted to molecular truth.

## Q1 is relative abundance anchoring
Q1 is blank-aware MS1 XIC relative abundance anchoring. It is not absolute quantification, pooled-QC drift correction or confirmed molecular abundance. The primary claim is therefore an abundance-anchored candidate-trait signal, not a concentration measurement.

## PE-driver dominated is not class-universal
PE-excluded sensitivity localizes the Q1 mean-DB signal to PE drivers. We therefore avoid class-universal remodeling claims and report the signal as PE-driver dominated.

## DreaMS is not a release-grade annotation model
DreaMS is used only as a scoped candidate-trait consistency layer. It supports high-DB PE spectral-trait consistency in the Q1 case set, while Q1 abundance anchoring determines driver status. It is not used for identity confirmation, driver classification or broad release-grade lipid annotation.

## Public subset caution
Public-only DreaMS benchmark subsets are reported to avoid overstating restricted full-face diagnostics. Moderate public PE-negative performance supports caution, not model release.
"""


def build_external_reader_packet() -> str:
    return """# External Reader Test Packet v0.4

Give the reader:

1. Title
2. Abstract v0.4
3. Figure 1
4. Figure 4
5. Figure 5
6. Figure 6

## Reader should be able to answer

- Why does the manuscript start with strict retrieval?
- What does Q1 add beyond candidate lipid rows?
- Why is the signal described as PE-driver dominated?
- What does DreaMS support?
- What does DreaMS not support?

## Pass answer

LMG1810 has harder strict retrieval, but an evidence-tiered workflow recovers a PE-driven abundance-anchored unsaturation trait signal. DreaMS supports high-DB PE trait consistency, while Q1 determines driver status. Candidate evidence is not confirmed identity.

## Fail answer

Any answer that says DreaMS identified PE drivers, Q1 is absolute quantification, or all lipid classes remodel universally indicates the abstract/Figure 1/Figure 6 wording needs revision.
"""


def build_supp_final_map() -> list[dict[str, str]]:
    return [
        {"table_id": "Table S1", "title": "Claim-evidence matrix", "first_main_text_citation": "Results 6", "final_status": "ready", "role": "claim boundaries and forbidden wording"},
        {"table_id": "Table S2", "title": "Statistical closure", "first_main_text_citation": "Results 4", "final_status": "ready", "role": "Q1 endpoints, bootstrap CI, mixed-model boundary"},
        {"table_id": "Table S3", "title": "DreaMS model scope", "first_main_text_citation": "Results 5", "final_status": "ready", "role": "conditional, diagnostic and out-of-scope faces"},
        {"table_id": "Table S4", "title": "Public-only DreaMS benchmark", "first_main_text_citation": "Results 5", "final_status": "ready", "role": "public reproducibility caution"},
        {"table_id": "Table S5", "title": "Source/license summary", "first_main_text_citation": "Methods or Results 6", "final_status": "ready", "role": "public/restricted reporting boundary"},
        {"table_id": "Table S6", "title": "Parser correction audit", "first_main_text_citation": "Results 3 or Methods", "final_status": "needs_final_file_path_check", "role": "lipid trait parsing governance"},
        {"table_id": "Table S7", "title": "Q1 hardening sensitivity", "first_main_text_citation": "Results 4", "final_status": "ready", "role": "blank, feature-collapse, Q2, PE sensitivity"},
        {"table_id": "Table S8", "title": "PE 7 dossier summary", "first_main_text_citation": "Results 5", "final_status": "ready", "role": "PE high-driver review"},
        {"table_id": "Table S9", "title": "Out-of-scope policy", "first_main_text_citation": "Results 6 or Discussion", "final_status": "ready", "role": "faces where exact DB/model claims are not allowed"},
    ]


def boundary_audit(text: str) -> list[dict[str, str]]:
    patterns = [
        "confirms",
        "confirmed molecular identity",
        "prove",
        "proves",
        "absolute quantification",
        "release-grade",
        "driver classification",
        "class-universal",
        "confirmed identities",
        "identified lipid",
    ]
    safe_tokens = [
        "not ",
        "does not",
        "no ",
        "rather than",
        "without",
        "cannot",
        "is not",
        "avoid",
        "prevents",
        "prevent",
        "not used",
        "does not claim",
        "boundary",
        "outside",
        "caution",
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
                        "allowed_context": "yes" if any(token in lower for token in safe_tokens) else "review",
                        "line_text": line,
                    }
                )
    return rows


def copy_inputs(out_dir: Path) -> list[Path]:
    copied = []
    copied += copy_tree_files(V03 / "figures", out_dir / "figures", {".png", ".pdf"})
    for src in [
        V03 / "FIGURE_1_TO_6_TEXT_CONSISTENCY_AUDIT.tsv",
        V03 / "FORBIDDEN_CLAIMS_AUDIT_V0_3.tsv",
        V03 / "SUPPLEMENTARY_TABLES_S1_S9_TEXT_CITATION_PLAN_V0_3.tsv",
        V03 / "FIGURE_STYLE_GUIDE_V0_3.md",
        FREEZE / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv",
        FREEZE / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md",
        FREEZE / "source_license_summary.tsv",
        DREAMS / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv",
        DREAMS / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv",
    ]:
        if src.exists():
            dst = out_dir / "supporting" / src.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(dst)
    return copied


def write_manifest(out_dir: Path, outputs: list[Path]) -> None:
    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "phase": "manuscript_v0_4_pre_submission_polish",
        "output_dir": str(out_dir),
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion_started": False,
        "positive_ion_exact_db_release": False,
        "pa_low_db_acquisition": False,
        "mixed_model_promoted_to_primary": False,
        "public_pe_negative_repair_training": False,
        "title": "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification",
        "outputs": [
            {"path": str(path), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in sorted(set(outputs), key=lambda p: str(p).lower())
            if path.exists() and path.is_file()
        ],
    }
    write_text(out_dir / "MANUSCRIPT_V0_4_MANIFEST.json", json.dumps(payload, indent=2, ensure_ascii=False))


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
    copied = copy_inputs(out_dir)

    title = "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification"
    abstract = build_abstract_v04()
    intro = build_intro_v04()
    results = build_results_v04()
    methods = build_methods_v04()
    discussion = build_discussion_v04()
    captions = build_captions_v04()
    natcomms = build_natcomms_structure()
    defensive = build_defensive_paragraphs()
    reader = build_external_reader_packet()

    manuscript = "\n\n".join(
        [
            f"# {title}\n\nWorking status: v0.4 pre-submission polishing draft from frozen evidence. No new experiments or model work.",
            abstract,
            intro,
            results,
            discussion,
            methods,
            captions,
        ]
    )

    text_paths = {
        "abstract": out_dir / "ABSTRACT_DRAFT_V0_4.md",
        "intro": out_dir / "INTRODUCTION_DRAFT_V0_4.md",
        "results": out_dir / "RESULTS_DRAFT_V0_4.md",
        "methods": out_dir / "METHODS_DRAFT_V0_4.md",
        "discussion": out_dir / "DISCUSSION_DRAFT_V0_4.md",
        "captions": out_dir / "FIGURE_CAPTIONS_V0_4.md",
        "natcomms": out_dir / "NATURE_COMMUNICATIONS_STRUCTURE_V0_4.md",
        "defensive": out_dir / "REVIEWER_DEFENSIVE_PARAGRAPHS_V0_4.md",
        "reader": out_dir / "EXTERNAL_READER_TEST_PACKET_V0_4.md",
        "manuscript": out_dir / "MANUSCRIPT_V0_4_DRAFT.md",
        "report": out_dir / "MANUSCRIPT_V0_4_ASSEMBLY_REPORT.md",
    }
    for key, text in [
        ("abstract", abstract),
        ("intro", intro),
        ("results", results),
        ("methods", methods),
        ("discussion", discussion),
        ("captions", captions),
        ("natcomms", natcomms),
        ("defensive", defensive),
        ("reader", reader),
        ("manuscript", manuscript),
    ]:
        write_text(text_paths[key], text)

    figure_qc_path = out_dir / "FIGURE_FINAL_QC_V0_4.tsv"
    supp_map_path = out_dir / "SUPPLEMENTARY_TABLES_S1_S9_FINAL_CITATION_MAP_V0_4.tsv"
    forbidden_path = out_dir / "FORBIDDEN_CLAIMS_AUDIT_V0_4.tsv"
    write_tsv(figure_qc_path, build_figure_final_qc())
    write_tsv(supp_map_path, build_supp_final_map())
    write_tsv(forbidden_path, boundary_audit("\n".join([abstract, intro, results, discussion, methods, captions, defensive])))

    report = f"""# Manuscript v0.4 Assembly Report

Generated at: {datetime.now(timezone.utc).isoformat()}

## Status

This is a pre-submission polishing package, not an experiment package.

- New experiments: no
- DreaMS training: no
- Positive-ion exact DB release: no
- PA low-DB acquisition: no
- Q1-v2 expansion: no
- Locked test opened: no
- Mixed model promoted to primary claim engine: no
- Public PE-negative repair training: no

## New in v0.4

- Language-de-noised Results with shorter governance section.
- Nature Communications structure scaffold.
- Introduction draft.
- Abstract v0.4.
- Figure final QC table.
- Supplementary S1-S9 final citation map.
- Reviewer defensive paragraphs.
- External reader test packet.
- Forbidden-claims audit.

## Core line

Retrieval harder, trait signal recoverable, PE-driven, evidence-governed.
"""
    write_text(text_paths["report"], report)

    outputs = copied + list(text_paths.values()) + [figure_qc_path, supp_map_path, forbidden_path]
    write_manifest(out_dir, outputs)
    outputs.append(out_dir / "MANUSCRIPT_V0_4_MANIFEST.json")
    mirror(out_dir, args.knowledge_output)

    print(json.dumps({"output_dir": str(out_dir), "knowledge_output": str(args.knowledge_output), "outputs": len(outputs)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
