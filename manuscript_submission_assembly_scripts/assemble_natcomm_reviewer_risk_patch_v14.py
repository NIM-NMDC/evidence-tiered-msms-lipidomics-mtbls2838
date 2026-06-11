from __future__ import annotations

import csv
import json
import re
import shutil
import zipfile
from datetime import datetime
from pathlib import Path


ROOT = Path(r"E:\Claude")
SRC = ROOT / "generated_libraries" / "MANUSCRIPT_V1_2_NATCOMM_REVIEWER_RISK_HARDENING_20260611" / "MANUSCRIPT_V1_2_NATCOMM_REVIEWER_RISK_HARDENED.md"
OUT = ROOT / "generated_libraries" / "MANUSCRIPT_V1_NATCOMM_REVIEWER_RISK_PATCH"


REVISED_ABSTRACT = """# Abstract

Non-targeted marine lipidomics often depends on confident molecular identification, yet exact MS/MS retrieval can weaken across environmental domains and obscure structural lipid traits relevant to adaptation. We introduce and apply an evidence-tiered MS/MS lipidomics workflow to MTBLS2838, separating strict spectral retrieval, lipid structural-trait candidate evidence, blank-aware MS1 abundance anchoring and scoped AI consistency across 830,423 latest representative MS/MS spectra. The framework showed that LMG1810 was a harder strict-retrieval domain than AE1409, with lower active-general threshold-pass retrieval despite broad candidate generation. Nevertheless, Q1 MS1 XIC relative abundance anchoring supported a higher relative abundance-weighted mean-DB and unsaturation-index direction in LMG1810. Risk closure showed that the mean-DB signal was PE-driver dominated rather than class-universal, while PUFA-chain-like fraction diverged as a secondary metric. A scoped DreaMS consistency layer supported high-DB PE spectral-trait consistency without confirming molecular identity or driver status. This framework supports auditable lipid structural-trait inference under incomplete molecular identification while preventing overclaiming of candidate and AI-derived evidence.
"""


REVISED_INTRODUCTION = """# Introduction

Marine lipidomes encode structural traits that are relevant to environmental adaptation, including acyl-chain length, double-bond content and polar headgroup composition. In MS/MS-based lipidomics, however, access to these traits is often mediated by molecular-identification workflows whose performance depends on spectral-library coverage, ion-mode compatibility and the similarity between query spectra and reference data. This creates a systematic blind spot for environmental lipidomics: samples that are biologically most informative, including non-model or environmentally extreme communities, can also be those in which exact molecular retrieval is least complete. If spectra without confident molecular identities are simply discarded, structural-trait information may be systematically underused.

Current analysis strategies often fall into two opposing modes. Restricting interpretation to confidently identified molecules is conservative, but it can discard trait information embedded in partially annotated or unassigned MS/MS spectra. Expanding candidate lists increases coverage, but risks converting weak candidate evidence into unsupported molecular claims. The goal is therefore not to choose between identity-centric pruning and ungoverned candidate expansion, but to separate identity-oriented retrieval, lipid structural-trait hypotheses, abundance anchoring and AI-derived consistency into auditable evidence layers.

Here, we introduce and apply an evidence-tiered MS/MS lipidomics framework for structural-trait assessment under incomplete molecular identification. The framework begins with an auditable query layer of 830,423 latest representative MS/MS spectra with spectrum-level provenance, quantifies strict spectral-retrieval difficulty, expands lipid structural-trait hypotheses through a lipid-focused candidate branch, and anchors selected candidate traits using blank-aware MS1 extracted-ion chromatogram relative abundance. We apply this framework to MTBLS2838 as a high-pressure environmental test case in which retrieval difficulty and lipid structural-trait recovery can be evaluated together.

We show that LMG1810 is a harder strict-retrieval domain than AE1409, yet blank-aware Q1 abundance anchoring supports an LMG1810-positive direction in relative abundance-weighted mean double bonds and unsaturation index. Risk-closure analyses localize this signal as PE-driver dominated rather than class-universal, and PUFA-chain-like fraction diverges from the primary double-bond metrics, narrowing the interpretation away from global PUFA enrichment. This pattern is compatible with a localized membrane-fluidity-related structural response, but the present evidence supports a PE-driver candidate-trait signal rather than a confirmed PE mechanism. DreaMS provides a scoped paper-class candidate-trait consistency layer supporting high-DB PE spectral traits, but it is not used as a molecular-identity confirmation system, driver classifier or release-grade lipid annotation model. Together, the workflow shows how lipid structural-trait signals can remain assessable when exact molecular retrieval is incomplete, provided that candidate, abundance and AI-derived evidence are explicitly governed.
"""


FIGURE1_CAPTION = """## Figure 1. Evidence-tiered MS/MS lipid structural-trait workflow.
The workflow transforms 830,423 latest representative MS/MS spectra into an auditable query layer and separates strict spectral retrieval, lipid candidate structural-trait expansion, blank-aware Q1 MS1 relative abundance anchoring, PE-driver risk closure and scoped DreaMS spectral-trait consistency. Each layer supports a distinct interpretation: strict retrieval evaluates identity-oriented candidate evidence, the lipid-focused branch expands candidate structural-trait hypotheses, Q1 anchors selected traits to relative MS1 abundance, and DreaMS provides model-scope-governed consistency evidence. Molecular identity, candidate traits, relative abundance and AI-derived consistency are treated as distinct evidence layers; candidate-trait evidence is not promoted to confirmed molecular identity without additional support.
"""


METHODS_DREAMS = """# Methods patch: DreaMS model-scope and leakage-control policy

DreaMS outputs were generated only after Q1 targets, PE high-driver candidates and matched controls had been defined. DreaMS predictions were not used to select Q1 targets, choose PE high-drivers, tune statistical endpoints or modify evidence tiers. No DreaMS model was trained, tuned or released for the manuscript claims.

Because third-party pretraining corpora cannot be exhaustively audited here, DreaMS outputs were interpreted only as scoped candidate-trait consistency evidence, not as independent molecular-identity confirmation. The manuscript does not claim complete separation between all public DreaMS pretraining spectra and MTBLS2838.
"""


METHODS_BOOTSTRAP = """# Methods patch: bootstrap and sensitivity analyses as primary inference

We used sample/deployment-level bootstrap confidence intervals and fixed sensitivity analyses as the primary inference layer rather than promoting mixed models to the main claim engine. The Q1 table is conditioned on retrieval, annotation-tier, blank, XIC and decoy gates, and candidate observability differs by deployment. Under such non-random, deployment-linked missingness, variance-component estimates may be sensitive to model specification.

Bootstrap and drop-class/drop-candidate sensitivity analyses were therefore used as conservative pressure tests, while mixed-model-ready tables were retained for future reanalysis. This does not state that mixed models are inappropriate in general; it states why they were not used to define the present manuscript claims.
"""


RESULTS_PUFA = """# Results patch: PUFA-chain-like divergence

The divergence of PUFA-chain-like fraction narrowed the biological interpretation. The Q1 signal should not be read as global PUFA enrichment; instead, it supported a PE-driver-dominated increase in relative abundance-weighted double-bond burden and unsaturation index.

The PE dependence localizes the recovered signal to a small, governed candidate set rather than expanding it into a class-universal remodeling claim. This divergence motivated PE-excluded and PE7-excluded sensitivity analyses and prevented interpretation of the Q1 signal as class-universal remodeling or global PUFA enrichment.
"""


DISCUSSION_PATCH = """# Discussion patch: reviewer-risk hardening

The workflow addresses a systematic blind spot in non-targeted environmental lipidomics: biologically informative spectra can fall below exact-identification confidence even when they retain structural-trait information. The evidence-tiered design therefore treats strict retrieval, candidate lipid traits, Q1 relative abundance anchoring and DreaMS consistency as separable evidence layers rather than as interchangeable routes to molecular identification.

The divergent PUFA-chain-like fraction was informative rather than contradictory, because it prevented us from interpreting the Q1 result as global PUFA enrichment. The result is better described as a PE-driver dominated, relative abundance-anchored structural-trait signal than as class-universal remodeling.

Because third-party pretraining corpora cannot be exhaustively audited here, DreaMS outputs were not treated as independent validation of molecular identity. DreaMS supports high-DB PE spectral-trait consistency under a scoped model-use policy, while Q1 MS1 abundance anchoring determines driver status.
"""


COVER_LETTER_PATCH = """# Cover letter patch

The study reframes incomplete retrieval as a governed measurement constraint rather than as a reason to discard MS/MS spectra without exact molecular identities.
"""


VERSION_GOVERNANCE_TABLE = """item\trecommended_supplementary_record
Pipeline1 representative layer version\tlatest representative MS/MS layer used for manuscript figures and tables
LSH strategy name\treported as latest representative MS/MS layer; LSH is a processing strategy, not a biological claim
Pipeline2 active general branch\tversion and manifest hash to be listed in Supplementary Table Sx
Lipid branch version\tlipid-focused candidate branch version and parser policy to be listed in Supplementary Table Sx
Parser correction rule set\tambiguous chain notation, missing DB labels and branch-specific notation checks
Q1 target policy\tblank-aware MS1 XIC relative abundance anchoring; not absolute quantification
DreaMS inference checkpoint / model-selection policy\tfixed PE-Q1 application model; facewise best models diagnostic only
Manifest hash\tarchive package hash / repository release tag to be added at submission
"""


RISK_PATTERNS = [
    ("marketing language", re.compile(r"dark marine lipidome|systemically truncated|rigid governance|robustly uncovers|successfully uncovers", re.I)),
    ("significance overclaim", re.compile(r"\bsignificant(?:ly)?\b", re.I)),
    ("prove/proof", re.compile(r"\bprove[sd]?\b|\bproof\b", re.I)),
    ("confirmed molecular identity", re.compile(r"confirmed molecular identit|confirm(?:ing|ed)? molecular identit", re.I)),
    ("absolute independence/no-leakage", re.compile(r"absolute physical isolation|absolute(?:ly)? no leakage|zero leakage|fully independent|completely independent", re.I)),
    ("membrane adaptation overclaim", re.compile(r"proves? membrane|confirmed mechanistic model|membrane fluidity adaptation", re.I)),
    ("absolute quantification", re.compile(r"absolute quantification", re.I)),
    ("release-grade", re.compile(r"release-grade", re.I)),
    ("global PUFA enrichment", re.compile(r"global PUFA enrichment", re.I)),
    ("class-universal", re.compile(r"class-universal", re.I)),
    ("reanalysis framing", re.compile(r"Here we reanalysed|Here, we reanalysed|reanalysed MTBLS2838", re.I)),
]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_tsv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def replace_section(text: str, start: str, end: str, replacement: str) -> str:
    i = text.index(start)
    j = text.index(end, i)
    return text[:i] + replacement.rstrip() + "\n\n\n" + text[j:]


def replace_figure1_caption(text: str) -> str:
    start = "## Figure 1. Evidence-tiered MS/MS lipid structural-trait workflow."
    end = "## Figure 2. LMG1810 is a harder strict-retrieval domain."
    i = text.index(start)
    j = text.index(end, i)
    return text[:i] + FIGURE1_CAPTION.rstrip() + "\n\n" + text[j:]


def patch_results4(text: str) -> str:
    needle = "The Q1 signal should not be read as global PUFA enrichment"
    if needle in text:
        return text
    existing = "This divergence narrowed, rather than weakened, the biological interpretation."
    if existing in text:
        return text.replace(existing, existing + " The Q1 signal should not be read as global PUFA enrichment; instead, it supported a PE-driver-dominated increase in relative abundance-weighted double-bond burden and unsaturation index.")
    anchor = "The opposing PUFA-chain-like fraction prevented this result from being interpreted as a global lipid-unsaturation shift."
    insert = (
        "The divergent PUFA-chain-like fraction narrowed the biological interpretation. "
        "The Q1 signal should not be read as global PUFA enrichment; instead, it supported a PE-driver-dominated increase in relative abundance-weighted double-bond burden and unsaturation index. "
        "The PE dependence localizes the recovered signal to a small, governed candidate set rather than expanding it into a class-universal remodeling claim. "
    )
    return text.replace(anchor, insert + anchor)


def patch_results5(text: str) -> str:
    sentence = "The DreaMS model used for the PE-Q1 decomposition was fixed by the manuscript model-selection policy; facewise best models were used only for diagnostic comparison."
    if sentence in text:
        return text
    anchor = "DreaMS therefore supports high-DB PE spectral-trait consistency; Q1 abundance anchoring determines driver status."
    if anchor in text:
        return text.replace(anchor, anchor + " " + sentence)
    fallback = "DreaMS therefore contributes scoped PE high-DB candidate-trait consistency, not confirmed molecular identity, driver-status validation or broad lipid annotation."
    return text.replace(fallback, fallback + " " + sentence)


def patch_discussion(text: str) -> str:
    first = "The workflow addresses a systematic blind spot in non-targeted environmental lipidomics: biologically informative spectra can fall below exact-identification confidence even when they retain structural-trait information."
    if first not in text:
        text = text.replace("# Discussion\n\n", "# Discussion\n\n" + first + " ")
    pufa = "The divergent PUFA-chain-like fraction was informative rather than contradictory, because it prevented us from interpreting the Q1 result as global PUFA enrichment."
    if pufa not in text:
        text = text.replace("The Q1 signal was also deliberately narrowed by its sensitivity structure.", pufa + " The Q1 signal was also deliberately narrowed by its sensitivity structure.")
    dreams = "Because third-party pretraining corpora cannot be exhaustively audited here, DreaMS outputs were not treated as independent validation of molecular identity."
    if dreams not in text:
        text = text.replace("DreaMS contributes to this evidence stack only as a scoped consistency layer.", dreams + " DreaMS contributes to this evidence stack only as a scoped consistency layer.")
    return text


def patch_methods(text: str) -> str:
    if "DreaMS outputs were generated only after Q1 targets" in text and "We used sample/deployment-level bootstrap confidence intervals" in text:
        return text
    dreams_body = "\n".join(METHODS_DREAMS.splitlines()[2:]).strip()
    bootstrap_body = "\n".join(METHODS_BOOTSTRAP.splitlines()[2:]).strip()
    insert = f"""

### DreaMS model-scope and leakage-control policy

{dreams_body}

### Statistical inference under candidate observability limits

{bootstrap_body}
"""
    anchor = "# Figure legends"
    return text.replace(anchor, insert + "\n\n" + anchor)


def boundary_status(line: str, pattern_name: str) -> tuple[str, str]:
    lower = line.lower()
    boundary_markers = [
        "not ",
        "does not",
        "without",
        "rather than",
        "boundary",
        "no ",
        "non-release",
        "prevent",
        "avoid",
        "caution",
        "not used",
        "should not",
        "is not",
        "are not",
        "was not",
        "were not",
        "cannot be",
        "incomplete",
        "retained for future",
        "narrow",
        "diverg",
    ]
    if pattern_name in {"global PUFA enrichment", "class-universal", "absolute independence/no-leakage", "absolute quantification", "release-grade"}:
        if any(marker in lower for marker in boundary_markers):
            return "pass_boundary_context", "term appears in explicit limitation or interpretation-narrowing context"
    if any(marker in lower for marker in boundary_markers):
        return "pass_boundary_context", "risk term appears in negated or boundary-limiting context"
    return "review", "manual copyedit check recommended"


def audit_text(text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, regex in RISK_PATTERNS:
            for match in regex.finditer(line):
                status, note = boundary_status(line, name)
                rows.append(
                    {
                        "line": str(lineno),
                        "risk_pattern": name,
                        "matched_text": match.group(0),
                        "status": status,
                        "note": note,
                        "line_text": line.strip(),
                    }
                )
    return rows


def make_full_patch() -> str:
    text = SRC.read_text(encoding="utf-8")
    text = replace_section(text, "# Abstract", "# Introduction", REVISED_ABSTRACT)
    text = replace_section(text, "# Introduction", "# Results", REVISED_INTRODUCTION)
    text = replace_figure1_caption(text)
    text = patch_results4(text)
    text = patch_results5(text)
    text = patch_methods(text)
    text = patch_discussion(text)
    return text


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)
    patched = make_full_patch()

    files = {
        "MANUSCRIPT_V1_4_NATCOMM_REVIEWER_RISK_PATCHED.md": patched,
        "INTRODUCTION_REVISED_FOR_NATCOMM_V2.md": REVISED_INTRODUCTION,
        "FIGURE1_CAPTION_REVISED_V2.md": FIGURE1_CAPTION,
        "METHODS_DREAMS_SCOPE_LEAKAGE_CONTROL_PATCH.md": METHODS_DREAMS,
        "METHODS_BOOTSTRAP_VS_MIXED_MODEL_PATCH.md": METHODS_BOOTSTRAP,
        "RESULTS_PUFA_DIVERGENCE_PATCH.md": RESULTS_PUFA,
        "DISCUSSION_REVIEWER_RISK_PATCH.md": DISCUSSION_PATCH,
        "COVER_LETTER_REVIEWER_RISK_PATCH.md": COVER_LETTER_PATCH,
        "Supplementary_Table_Pipeline_Parser_Version_Governance_DRAFT.tsv": VERSION_GOVERNANCE_TABLE,
    }
    for name, content in files.items():
        write(OUT / name, content)

    audit_rows = audit_text(
        patched
        + "\n"
        + METHODS_DREAMS
        + "\n"
        + METHODS_BOOTSTRAP
        + "\n"
        + RESULTS_PUFA
        + "\n"
        + DISCUSSION_PATCH
        + "\n"
        + COVER_LETTER_PATCH
    )
    review_rows = sum(1 for row in audit_rows if row["status"] == "review")
    write_tsv(
        OUT / "FINAL_FORBIDDEN_CLAIMS_AUDIT_AFTER_PATCH.tsv",
        audit_rows,
        ["line", "risk_pattern", "matched_text", "status", "note", "line_text"],
    )

    qc_rows = [
        {"item": "abstract_uses_introduce_and_apply", "status": "pass" if "We introduce and apply an evidence-tiered MS/MS lipidomics workflow" in patched else "review"},
        {"item": "introduction_systematic_blind_spot", "status": "pass" if "systematic blind spot" in patched else "review"},
        {"item": "binary_trap_present", "status": "pass" if "identity-centric pruning" in patched and "ungoverned candidate expansion" in patched else "review"},
        {"item": "framework_not_reanalysis", "status": "pass" if "Here, we introduce and apply an evidence-tiered MS/MS lipidomics framework" in patched else "review"},
        {"item": "dreams_scope_leakage_policy_present", "status": "pass" if "DreaMS predictions were not used to select Q1 targets" in patched else "review"},
        {"item": "bootstrap_rationale_present", "status": "pass" if "non-random, deployment-linked missingness" in patched else "review"},
        {"item": "pufa_divergence_interpretation_present", "status": "pass" if "should not be read as global PUFA enrichment" in patched else "review"},
        {"item": "model_selection_policy_present", "status": "pass" if "fixed by the manuscript model-selection policy" in patched else "review"},
        {"item": "no_forbidden_review_rows", "status": "pass" if review_rows == 0 else "review"},
    ]
    write_tsv(OUT / "NATCOMM_REVIEWER_RISK_PATCH_QC.tsv", qc_rows, ["item", "status"])

    report = f"""# Nature Communications reviewer-risk patch report v1.4

Generated: {datetime.now().isoformat(timespec='seconds')}

## Scope

This package implements a Nature Communications editor/reviewer pressure scan as manuscript text patches only. It does not run new experiments, train DreaMS, open locked tests, change Q1 endpoints or alter frozen numeric results.

## Implemented pressure-scan patches

- Abstract reframed from dataset reanalysis to an evidence-tiered MS/MS lipidomics workflow.
- Introduction upgraded from mild tension to a systematic blind spot, with an explicit identity-centric pruning versus ungoverned candidate expansion trap.
- MTBLS2838 framed as a high-pressure environmental test case for the framework.
- Figure 1 caption rewritten as an evidence dictionary for identity-oriented retrieval, candidate traits, relative abundance anchoring and scoped AI consistency.
- Methods patches added for DreaMS model-scope/leakage-control and bootstrap/sensitivity rather than mixed-model primary inference.
- Results and Discussion patches added for PUFA-chain-like divergence as interpretation narrowing rather than contradiction.
- Cover-letter sentence added to frame incomplete retrieval as a governed measurement constraint.

## Audit

- Risk-term rows: {len(audit_rows)}
- Rows requiring manual review: {review_rows}
"""
    write(OUT / "NATCOMM_REVIEWER_RISK_PATCH_REPORT.md", report)

    manifest = {
        "package": "MANUSCRIPT_V1_NATCOMM_REVIEWER_RISK_PATCH",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source_manuscript": str(SRC),
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion": False,
        "mixed_model_promoted_to_primary_claim_engine": False,
        "forbidden_claim_review_rows": review_rows,
        "files": sorted([path.name for path in OUT.iterdir() if path.is_file()]),
    }
    write(OUT / "MANUSCRIPT_V1_NATCOMM_REVIEWER_RISK_PATCH_MANIFEST.json", json.dumps(manifest, indent=2))

    zip_path = OUT.with_suffix(".zip")
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(OUT.iterdir()):
            if path.is_file():
                zf.write(path, arcname=f"{OUT.name}/{path.name}")

    print(f"Wrote {OUT}")
    print(f"Wrote {zip_path}")
    print(f"Risk rows: {len(audit_rows)}; review rows: {review_rows}")


if __name__ == "__main__":
    main()
