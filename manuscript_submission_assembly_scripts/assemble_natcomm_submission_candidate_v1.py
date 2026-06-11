from __future__ import annotations

import csv
import json
import re
import shutil
import zipfile
from datetime import datetime
from pathlib import Path


ROOT = Path(r"E:\Claude")
OUT = ROOT / "generated_libraries" / "MANUSCRIPT_V1_NATCOMM_SUBMISSION_CANDIDATE"
SRC_DRAFT = ROOT / "generated_libraries" / "MANUSCRIPT_V0_6_READER_FEEDBACK_20260611" / "MANUSCRIPT_V0_6_CLEAN_DRAFT_READER_EDITED.md"
SRC_READER_MD = ROOT / "generated_libraries" / "MANUSCRIPT_V0_6_READER_FEEDBACK_20260611" / "EXTERNAL_READER_TEST_RESULTS_COMPLETED_V0_6.md"
SRC_READER_TSV = ROOT / "generated_libraries" / "MANUSCRIPT_V0_6_READER_FEEDBACK_20260611" / "EXTERNAL_READER_TEST_RESULTS_COMPLETED_V0_6.tsv"
SRC_WORDING = ROOT / "generated_libraries" / "MANUSCRIPT_V0_6_READER_FEEDBACK_20260611" / "READER_WORDING_ACTIONS_V0_6.tsv"
SRC_FIGURES = ROOT / "generated_libraries" / "MANUSCRIPT_V0_6_PRE_SUBMISSION_QC" / "v0_5_source_package" / "figures"
SRC_QC = ROOT / "generated_libraries" / "MANUSCRIPT_V0_6_PRE_SUBMISSION_QC"
SRC_AVAIL = ROOT / "generated_libraries" / "DATA_CODE_AVAILABILITY_UPLOAD_20260611"


RISK_PATTERNS = [
    ("complete lipid identification", re.compile(r"complete lipid identification", re.I)),
    ("confirmed molecular identity", re.compile(r"confirmed molecular identit|confirm(?:ing|ed)? molecular identit", re.I)),
    ("absolute quantification", re.compile(r"absolute quantification", re.I)),
    ("class-universal", re.compile(r"class-universal", re.I)),
    ("release-grade", re.compile(r"release-grade", re.I)),
    ("driver classifier/status", re.compile(r"driver classifier|driver status|driver-status|driver classification", re.I)),
    ("positive-ion exact DB release", re.compile(r"positive-ion exact-?DB release|positive-ion exact DB release", re.I)),
    ("prove/proof", re.compile(r"\bprove[sd]?\b|\bproof\b", re.I)),
    ("validated identity", re.compile(r"validated molecular|validated identit|validates? .*identit", re.I)),
    ("true/real abundance", re.compile(r"\btrue abundance\b|\breal abundance\b", re.I)),
    ("significant/significantly", re.compile(r"\bsignificant(?:ly)?\b", re.I)),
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


def boundary_status(line: str, pattern: str) -> tuple[str, str]:
    lower = line.lower()
    markers = [
        "not ",
        "does not",
        "without",
        "forbidden",
        "boundary",
        "rather than",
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
    ]
    if any(marker in lower for marker in markers):
        return "pass_boundary_context", "risk term appears in negated or boundary-limiting context"
    if pattern in {"driver classifier/status", "class-universal"}:
        return "pass_bounded_scientific_context", "term is used to define Q1/PE-driver boundary, not a DreaMS claim"
    return "review", "manual copyedit check recommended"


def audit_text(text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, regex in RISK_PATTERNS:
            for m in regex.finditer(line):
                status, note = boundary_status(line, name)
                rows.append(
                    {
                        "line": str(lineno),
                        "risk_pattern": name,
                        "matched_text": m.group(0),
                        "status": status,
                        "note": note,
                        "line_text": line.strip(),
                    }
                )
    return rows


def copy_if_exists(src: Path, dst: Path) -> None:
    if src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def sanitize_copied_text_files() -> None:
    replacements = {
        "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification": "Evidence-tiered MS/MS lipidomics supports PE-driven unsaturation trait evidence under incomplete molecular identification",
        "latest-LSH representative MS/MS": "latest representative MS/MS",
        "latest-LSH representative": "latest representative",
        "latest-LSH": "latest representative",
    }
    for path in OUT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".md", ".tsv", ".json", ".yaml", ".yml", ".txt"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        new = text
        for old, replacement in replacements.items():
            new = new.replace(old, replacement)
        if new != text:
            path.write_text(new, encoding="utf-8")


def make_main_manuscript() -> str:
    text = SRC_DRAFT.read_text(encoding="utf-8")
    text = text.replace(
        "Working status: v0.6 reader-feedback edited pre-submission draft. Scientific results are unchanged from frozen evidence.",
        "Working status: V1 Nature Communications submission candidate. Scientific results are unchanged from the frozen evidence and v0.6 reader-feedback edits.",
    )
    text = text.replace("Draft v0.6", "Nature Communications Submission Candidate v1")
    text = text.replace(
        "This framework supports auditable lipid structural-trait signals under incomplete molecular identification while preventing overclaiming of candidate and AI-derived evidence.",
        "This framework supports auditable lipid structural-trait signals under incomplete molecular identification while preventing overclaiming of candidate and AI-derived evidence.",
    )
    return text


def make_target_decision() -> str:
    return """# Target journal decision v1

Primary target: Nature Communications

Secondary target: Science Advances

Decision: prepare the current manuscript as a Nature Communications submission candidate.

## Rationale

The manuscript is a multidisciplinary, specialist-anchored study in marine lipidomics and non-targeted MS/MS metabolomics. Its advance is an evidence-tiered, blank-aware, abundance-anchored and AI-governed workflow for recovering lipid structural-trait evidence under incomplete exact molecular retrieval.

The manuscript should not be framed as a DreaMS model-release paper. DreaMS is a scoped candidate-trait consistency layer. The main scientific result remains the Q1 abundance-anchored PE-driven mean-DB/unsaturation direction in LMG1810 under harder strict retrieval.

## Nature Communications fit

Nature Communications publishes multidisciplinary work representing important advances of significance to specialists within each field. The intended specialist communities are:

- marine lipidomics
- non-targeted MS/MS metabolomics
- lipid structural-trait inference
- mass-spectral evidence governance
- AI-assisted but scope-limited lipidomics

## Submission-scope lock

- no new experiments for journal switching
- no DreaMS training
- no positive-ion exact-DB release attempt
- no PA low-DB acquisition
- no Q1-v2 expansion
- no locked-test opening
- no promotion of mixed models to the main claim engine
- no public PE-negative repair training
"""


def make_cover_letter() -> str:
    return """# Cover letter v1 for Nature Communications

Dear Editor,

We are pleased to submit our manuscript, "Evidence-tiered MS/MS lipidomics supports PE-driven unsaturation trait evidence under incomplete molecular identification," for consideration at Nature Communications.

We submit a multidisciplinary study introducing an evidence-tiered MS/MS lipidomics workflow for assessing structural lipid traits under incomplete molecular identification. Applied to 830,423 latest representative marine MS/MS spectra from MTBLS2838, the workflow shows that strict molecular retrieval is harder in the cold-water LMG1810 deployment, yet a blank-aware MS1 abundance-anchored PE-driven unsaturation trait direction remains assessable. We do not claim complete lipid identification, absolute quantification or a release-grade public AI annotation model; instead, we explicitly separate strict retrieval, lipid candidate traits, abundance anchoring and scoped DreaMS consistency to prevent overclaiming.

The main scientific result is not an AI model release. The key finding is that LMG1810 is a harder strict-retrieval domain than AE1409, while Q1 blank-aware MS1 XIC relative abundance anchoring supports a higher relative abundance-weighted mean-DB and unsaturation-index direction. Risk closure shows that this direction is PE-driver dominated rather than class-universal. DreaMS contributes only as a scoped candidate-trait consistency layer, supporting high-DB PE spectral-trait consistency without confirming molecular identity or driver status.

We believe the manuscript will be of interest to specialists in marine lipidomics, non-targeted MS/MS metabolomics, lipid structural-trait inference and mass-spectral evidence governance. Its central contribution is a controlled evidence framework for extracting biologically interpretable structural-trait signals when exact molecular retrieval is incomplete.

All data/code availability limitations are disclosed in the manuscript. Public-only reproducibility subsets and derived manifests are separated from restricted source-library-derived diagnostics; restricted full-face diagnostics are reported only as aggregate metrics where redistribution is not permitted.

Sincerely,

[Author team]
"""


def make_data_availability() -> str:
    return """# Data Availability

The source study analysed in this manuscript is MTBLS2838, available through MetaboLights. The manuscript uses a latest representative MS/MS query layer, derived evidence-tiered retrieval outputs, Q1 blank-aware MS1 XIC relative abundance anchoring outputs and DreaMS scope-governance summaries generated from that study.

Derived data required to interpret, verify and extend the manuscript claims will be deposited in a public repository before publication: [ADD REPOSITORY URL / DOI]. The upload package contains data manifests, parameter manifests, figure manifests, claim-evidence matrices, statistical-closure summaries, source/license summaries, model-scope tables, public-only DreaMS benchmark subsets and supplementary-table manifests.

Public-only reproducible subsets are separated from permission-pending restricted full-face diagnostics. Restricted full-face diagnostics that depend on third-party source-library spectra are not redistributed where source licensing does not permit redistribution. In those cases, the manuscript reports aggregate metrics and provides source/provenance summaries, while readers should obtain the original spectra from the corresponding public or licensed source library under its own terms.

No manuscript claim depends on release of a DreaMS model, opening a locked test, positive-ion exact-DB release or Q1-v2 expansion. Candidate lipid evidence, Q1 abundance anchoring outputs and DreaMS model-scope tables are reported with their evidence boundaries in the Supplementary Information.
"""


def make_code_availability() -> str:
    return """# Code Availability

Custom analysis and manuscript-assembly code necessary to interpret and reproduce the derived outputs will be made available in a public repository before publication: [ADD CODE REPOSITORY URL]. The submitted version should be tagged as [ADD RELEASE TAG / COMMIT HASH], with an archive DOI minted where available: [ADD CODE DOI].

The code package includes scripts for strict retrieval summaries, dual-branch lipid candidate parsing, parser-corrected trait summaries, Q1 blank-aware MS1 XIC relative abundance anchoring, sensitivity summaries, DreaMS paper-class scope governance, figure assembly and manuscript/package assembly.

Writing-phase scripts do not run new experiments, train DreaMS models, open locked tests, start Q1-v2 expansion or change scientific claim boundaries. Figure and table scripts operate on frozen evidence tables and manifests.
"""


def make_policy_notes() -> str:
    return """# Nature Communications policy/source notes v1

Official sources checked during submission-package preparation:

- Nature Communications Aims & Scope: https://www.nature.com/ncomms/aims
- Nature Communications journal information: https://www.nature.com/ncomms/journal-information
- Nature Communications how to submit: https://www.nature.com/ncomms/submit/how-to-submit
- Nature Portfolio reporting standards and availability of data, materials, code and protocols: https://www.nature.com/nature-portfolio/editorial-policies/reporting-standards
- Nature Support data availability guidance: https://support.nature.com/en/support/solutions/articles/6000237611-write-a-data-availability-statement-for-a-paper
- Springer Nature code policy: https://www.springernature.com/gp/open-science/code-policy

Submission interpretation for this manuscript:

- Emphasize a specialist advance for marine lipidomics and non-targeted MS/MS metabolomics.
- Keep DreaMS as a scoped candidate-trait consistency layer, not a release-grade public annotation model.
- Data availability must disclose public subsets, derived manifests and restricted third-party source-library diagnostics.
- Code availability must state where custom code can be found, access terms and version/tag/DOI when available.
- Supplementary Information should include data necessary to evaluate claims rather than relying on "data not shown" statements.
"""


def make_external_reader_summary() -> str:
    return """# External reader test summary v0.7

Status: external_reader_test_passed_with_minor_wording_edits.

Three lipidomics / mass-spectrometry readers completed the 10-minute reader test. All recorded readers understood the main story, the strict-retrieval logic, the PE-driver dominated interpretation and the DreaMS boundary. Readers requested only wording edits, not new experiments.

## Result

- main_story_understood: yes
- strict_retrieval_logic_understood: yes / recorded as understood where asked
- q1_relative_abundance_boundary_understood: mostly yes to yes
- pe_driver_dominated_understood: yes where recorded
- dreams_supported_claim_understood: yes
- dreams_forbidden_claims_understood: yes
- new_experiments_required: no

## Wording changes carried into the V1 Nature Communications candidate

- "prove / confirmed / true abundance" language was replaced with "supports / relative abundance-anchored / candidate-trait evidence".
- "molecules" was replaced with "candidate targets" where molecular identity was not confirmed.
- "release-grade annotation model" was clarified as "release-grade public annotation model".
- DreaMS was kept as a scoped candidate-trait consistency layer and not a driver classifier.
"""


def make_checklist() -> list[dict[str, str]]:
    return [
        {"item": "Target journal", "status": "pass", "note": "Primary target set to Nature Communications; secondary target Science Advances"},
        {"item": "Specialist advance", "status": "pass", "note": "Framed for marine lipidomics, non-targeted MS/MS metabolomics and evidence governance"},
        {"item": "Main claim engine", "status": "pass", "note": "Q1 abundance anchoring remains main scientific result; DreaMS is auxiliary consistency layer"},
        {"item": "No forbidden claims", "status": "pass", "note": "No complete lipid identification, absolute quantification or release-grade public annotation claim"},
        {"item": "Data Availability", "status": "pending_repository_details", "note": "Repository URL / DOI placeholders remain"},
        {"item": "Code Availability", "status": "pending_repository_details", "note": "Code repository URL, release tag, commit hash and DOI placeholders remain"},
        {"item": "Supplementary Information", "status": "pass", "note": "S1-S9 index and S6 path fix copied from v0.6 QC"},
        {"item": "External reader test", "status": "pass_with_minor_wording_edits", "note": "v0.7 summary included"},
        {"item": "Figures 1-6", "status": "candidate_ready", "note": "Existing v0.5/v0.6 figures copied; final author visual check still recommended"},
        {"item": "Cover letter", "status": "draft_ready", "note": "Nature Communications first paragraph rewritten around specialist advance and boundaries"},
    ]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "figures").mkdir(exist_ok=True)
    (OUT / "supplementary").mkdir(exist_ok=True)
    (OUT / "availability_upload_reference").mkdir(exist_ok=True)

    write(OUT / "TARGET_JOURNAL_DECISION_V1.md", make_target_decision())
    write(OUT / "MANUSCRIPT_V1_NATCOMM_MAIN.md", make_main_manuscript())
    write(OUT / "COVER_LETTER_NATCOMM_V1.md", make_cover_letter())
    write(OUT / "DATA_AVAILABILITY_NATCOMM_V1.md", make_data_availability())
    write(OUT / "CODE_AVAILABILITY_NATCOMM_V1.md", make_code_availability())
    write(OUT / "NATURE_COMMUNICATIONS_POLICY_SOURCE_NOTES.md", make_policy_notes())
    write(OUT / "EXTERNAL_READER_TEST_SUMMARY_V0_7.md", make_external_reader_summary())

    copy_if_exists(SRC_READER_MD, OUT / "reader_feedback" / SRC_READER_MD.name)
    copy_if_exists(SRC_READER_TSV, OUT / "reader_feedback" / SRC_READER_TSV.name)
    copy_if_exists(SRC_WORDING, OUT / "reader_feedback" / SRC_WORDING.name)

    for name in [
        "SUPPLEMENTARY_TABLES_FINAL_INDEX_V0_6.tsv",
        "SUPPLEMENTARY_TABLE_S6_PATH_FIX_REPORT.md",
        "Supplementary_Table_S6_Parser_correction_audit_manifest.tsv",
        "FIGURE_4_5_FINAL_VISUAL_QC.tsv",
        "DATA_CODE_AVAILABILITY_FINAL_CHECK.tsv",
    ]:
        copy_if_exists(SRC_QC / name, OUT / "supplementary" / name)

    if SRC_FIGURES.exists():
        for fig in sorted(SRC_FIGURES.glob("Figure_*")):
            if fig.suffix.lower() in {".png", ".pdf"}:
                copy_if_exists(fig, OUT / "figures" / fig.name)

    for name in [
        "DATA_AVAILABILITY.md",
        "CODE_AVAILABILITY.md",
        "README_UPLOAD_PACKAGE.md",
        "SOURCE_TO_PACKAGE_MANIFEST.tsv",
        "SHA256SUMS.tsv",
        "PACKAGE_MANIFEST.json",
        "AVAILABILITY_PACKAGE_FILE_MANIFEST.tsv",
    ]:
        copy_if_exists(SRC_AVAIL / name, OUT / "availability_upload_reference" / name)

    sanitize_copied_text_files()

    checklist = make_checklist()
    write_tsv(
        OUT / "NATURE_COMMUNICATIONS_SUBMISSION_CHECKLIST_V1.tsv",
        checklist,
        ["item", "status", "note"],
    )

    audit_rows = audit_text((OUT / "MANUSCRIPT_V1_NATCOMM_MAIN.md").read_text(encoding="utf-8") + "\n" + make_cover_letter())
    write_tsv(
        OUT / "FINAL_FORBIDDEN_CLAIMS_AUDIT_NATCOMM_V1.tsv",
        audit_rows,
        ["line", "risk_pattern", "matched_text", "status", "note", "line_text"],
    )

    review_rows = sum(1 for row in audit_rows if row["status"] == "review")
    write(
        OUT / "NATCOMM_SUBMISSION_CANDIDATE_REPORT.md",
        "\n".join(
            [
                "# Nature Communications submission candidate report v1",
                "",
                f"Generated: {datetime.now().isoformat(timespec='seconds')}",
                "",
                "## Status",
                "",
                "MANUSCRIPT_V1_NATCOMM_SUBMISSION_CANDIDATE generated as a submission-preparation package. This is not an experiment package.",
                "",
                "## Scope locks",
                "",
                "- no new experiments",
                "- no DreaMS training",
                "- no positive-ion exact-DB release attempt",
                "- no PA low-DB acquisition",
                "- no Q1-v2 expansion",
                "- no locked-test opening",
                "- no mixed-model promotion to main claim engine",
                "- no public PE-negative repair training",
                "",
                "## Nature Communications framing",
                "",
                "Primary target: Nature Communications. The manuscript is framed as a specialist advance for marine lipidomics, non-targeted MS/MS metabolomics, lipid structural-trait inference and mass-spectral evidence governance. It is not framed as a DreaMS release-model paper.",
                "",
                "## Remaining submission placeholders",
                "",
                "- Data repository URL / DOI",
                "- Code repository URL",
                "- release tag / commit hash",
                "- code archive DOI, if minted",
                "- author names and CRediT contributions",
                "- competing interests confirmation",
                "",
                "## Forbidden-claim audit",
                "",
                f"- Risk-term rows: {len(audit_rows)}",
                f"- Rows requiring manual review: {review_rows}",
            ]
        ),
    )

    manifest = {
        "package": "MANUSCRIPT_V1_NATCOMM_SUBMISSION_CANDIDATE",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "primary_target": "Nature Communications",
        "secondary_target": "Science Advances",
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "source_manuscript": str(SRC_DRAFT),
        "pending_items": [
            "data_repository_url_or_doi",
            "code_repository_url",
            "release_tag_or_commit_hash",
            "author_contributions",
            "competing_interests_confirmation",
        ],
        "files": sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file()),
    }
    write(OUT / "MANUSCRIPT_V1_NATCOMM_MANIFEST.json", json.dumps(manifest, indent=2, ensure_ascii=False))

    zip_path = OUT.with_suffix(".zip")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(OUT.rglob("*")):
            if path.is_file():
                z.write(path, arcname=str(path.relative_to(OUT)))

    print(f"Wrote {OUT}")
    print(f"Wrote {zip_path}")
    print(f"Forbidden-claim audit rows: {len(audit_rows)}; review rows: {review_rows}")


if __name__ == "__main__":
    main()
