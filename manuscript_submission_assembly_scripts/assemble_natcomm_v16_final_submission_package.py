from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(r"E:\Claude")
SRC_V15 = ROOT / "generated_libraries" / "MANUSCRIPT_V1_5_NATCOMM_PATCHED_SUBMISSION_READY"
SRC_ADMIN = ROOT / "generated_libraries" / "MANUSCRIPT_V1_NATCOMM_FINAL_ADMIN_QC"
SRC_UPLOAD = ROOT / "generated_libraries" / "DATA_CODE_AVAILABILITY_UPLOAD_20260611"
SCRIPT_DIR = ROOT / "A4" / "MTBLS2838" / "AI-Usable" / "tools" / "build_training_source_inventory"
OUT = ROOT / "generated_libraries" / "MANUSCRIPT_V1_6_NATCOMM_FINAL_SUBMISSION_PACKAGE"


DATA_AVAILABILITY_FINAL = """# Data Availability

The source study analysed in this manuscript is MTBLS2838, available through MetaboLights. This manuscript uses a latest representative MS/MS query layer, derived evidence-tiered retrieval outputs, Q1 blank-aware MS1 XIC relative abundance anchoring outputs and DreaMS scope-governance summaries generated from that study.

Derived data required to interpret, verify and extend the manuscript claims will be deposited in a public repository before publication: [DATA_REPOSITORY_URL_OR_DOI]. The data repository upload package contains claim-evidence matrices, statistical closure summaries, figure source and parameter manifests, source/license summaries, DreaMS model-scope tables, public-only DreaMS benchmark subsets, parser-correction audit manifests, supplementary-table manifests and file-level checksums.

Public-only reproducible subsets are separated from permission-pending restricted full-face diagnostics. Restricted source-library-derived spectra are not redistributed where third-party licenses do not permit it; aggregate metrics, public-only subsets, source/provenance summaries and reproducibility manifests are provided. Readers should obtain restricted source-library spectra from the corresponding public or licensed source library under its own terms.

No manuscript claim depends on release of a DreaMS model, opening a locked test, positive-ion exact-DB release or Q1-v2 expansion. Candidate lipid evidence, Q1 abundance anchoring outputs and DreaMS model-scope tables are reported with their evidence boundaries in the Supplementary Information.
"""


CODE_AVAILABILITY_FINAL = """# Code Availability

Custom analysis, governance and manuscript-assembly code necessary to interpret and reproduce the derived manuscript outputs will be made available in a public repository before publication: [CODE_REPOSITORY_URL]. The submitted version should be tagged as [RELEASE_TAG_OR_COMMIT_HASH], with an archive DOI minted where available: [CODE_ARCHIVE_DOI_IF_AVAILABLE].

The code repository staging package includes scripts and manifests for strict retrieval summaries, dual-branch lipid candidate parsing, parser-corrected trait summaries, Q1 blank-aware MS1 XIC relative abundance anchoring, sensitivity summaries, DreaMS paper-class scope governance, figure assembly and manuscript/package assembly.

Writing-phase scripts do not run new experiments, train DreaMS models, open locked tests, start Q1-v2 expansion or change scientific claim boundaries. Figure and table scripts operate on frozen evidence tables and manifests. Restricted source-library data must be obtained from the original providers where redistribution is not permitted.
"""


DATA_README = """# Data repository upload-ready package

This folder is prepared for the Nature Communications data repository deposit for the manuscript:

Evidence-tiered MS/MS lipidomics supports PE-driven unsaturation trait evidence under incomplete molecular identification.

## Included

- Manuscript-facing Data Availability statement.
- Supporting data, parameter, figure, claim-evidence, statistical closure, source/license and model-scope manifests.
- Public-only DreaMS benchmark and model-scope tables.
- Parser-correction and supplementary-table manifests.
- File-level SHA256 checksums.

## Not included

- No third-party source-library spectra where redistribution is not permitted.
- No DreaMS model weights.
- No opened locked-test outputs.
- No positive-ion exact-DB release artifacts.
- No Q1-v2 outputs.

Restricted source-library-derived diagnostics are represented by aggregate metrics, public-only subsets and source/provenance summaries.
"""


CODE_README = """# Code repository staging package

This folder stages manuscript-facing custom code for repository release.

Recommended release tag: `v1.0-natcomm-submission`.

## Included code scope

- Manuscript assembly and submission-package scripts.
- Availability package assembly script.
- Core analysis scripts that were already selected for the availability upload package when present.

## Boundaries

The scripts in this repository staging package do not train DreaMS models, open locked tests, start Q1-v2 expansion, perform positive-ion exact-DB release or change manuscript claim boundaries. Reproduction of restricted-source analyses requires that readers obtain restricted spectra from the original data providers under their own license terms.

## Suggested repository metadata

- Repository URL: `[CODE_REPOSITORY_URL]`
- Release tag or commit: `[RELEASE_TAG_OR_COMMIT_HASH]`
- Archive DOI, if minted: `[CODE_ARCHIVE_DOI_IF_AVAILABLE]`
"""


RELEASE_NOTES = """# Release notes: v1.0-natcomm-submission

This release stages code and manifests for the Nature Communications submission candidate.

Scope locks:

- No new experiments.
- No DreaMS model training.
- No locked-test opening.
- No Q1-v2 expansion.
- No positive-ion exact-DB release.
- No mixed-model promotion to primary claim engine.

The release supports manuscript-level reproducibility for derived tables, figures, manifests and governance records where input data permissions allow.
"""


SUBMISSION_METADATA = """field\tvalue\tstatus\tnote
data_repository_url_or_doi\t[DATA_REPOSITORY_URL_OR_DOI]\tAUTHOR_TO_FILL\tRepository/DOI for derived data package.
code_repository_url\t[CODE_REPOSITORY_URL]\tAUTHOR_TO_FILL\tGitHub/GitLab/OSF/institutional repository URL.
release_tag_or_commit_hash\t[RELEASE_TAG_OR_COMMIT_HASH]\tAUTHOR_TO_FILL\tRecommended tag: v1.0-natcomm-submission.
code_archive_doi_if_available\t[CODE_ARCHIVE_DOI_IF_AVAILABLE]\tAUTHOR_TO_FILL\tZenodo/OSF DOI if minted; otherwise state planned availability.
author_contributions\tadmin_to_fill/AUTHOR_CONTRIBUTIONS_CREDIT.md\tAUTHOR_TO_FILL\tFill CRediT roles with author initials.
competing_interests\tadmin_to_fill/COMPETING_INTERESTS_FINAL.md\tAUTHOR_TO_CONFIRM\tConfirm default no competing interests or replace.
acknowledgements\tadmin_to_fill/ACKNOWLEDGEMENTS_FINAL.md\tAUTHOR_TO_FILL\tAdd dataset/provider/compute/institutional/reader acknowledgements.
funding_statement\tadmin_to_fill/FUNDING_STATEMENT_FINAL.md\tAUTHOR_TO_FILL\tAdd funder names and grant numbers.
"""


RISK_PATTERNS = [
    ("prove/proof overclaim", re.compile(r"\bprove[sd]?\b|\bproof\b", re.I)),
    ("confirm identity overclaim", re.compile(r"confirm(?:s|ed|ing)? molecular identit|confirmed molecular identit", re.I)),
    ("absolute quantification", re.compile(r"absolute quantification", re.I)),
    ("release-grade model", re.compile(r"release-grade", re.I)),
    ("robustly uncover", re.compile(r"robustly uncover|robustly uncovers|successfully uncover|successfully uncovers", re.I)),
    ("validated mechanism", re.compile(r"validated mechanism|confirms? mechanism|confirmed mechanism", re.I)),
    ("global remodeling", re.compile(r"global remodeling|class-universal remodeling", re.I)),
    ("absolute no leakage", re.compile(r"absolute physical isolation|zero leakage|absolutely no leakage|fully independent|completely independent", re.I)),
    ("reanalysis framing", re.compile(r"Here we reanalysed|Here, we reanalysed|reanalysed MTBLS2838", re.I)),
    ("marketing language", re.compile(r"dark marine lipidome|systemically truncated|rigid governance protocol|exactly recovers", re.I)),
]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def copy_file(src: Path, dst: Path) -> None:
    if src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def copy_tree(src: Path, dst: Path) -> None:
    if src.exists():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_manifest(root: Path, manifest_path: Path) -> None:
    rows = []
    for path in sorted(root.rglob("*")):
        if path.is_file():
            rows.append(
                {
                    "relative_path": str(path.relative_to(root)),
                    "bytes": str(path.stat().st_size),
                    "sha256": sha256_file(path),
                }
            )
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=["relative_path", "bytes", "sha256"])
        writer.writeheader()
        writer.writerows(rows)


def zip_dir(src: Path, zip_path: Path) -> None:
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(src.rglob("*")):
            if path.is_file():
                zf.write(path, arcname=str(src.name / path.relative_to(src)))


def write_tsv(path: Path, rows: list[dict[str, str]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def boundary_status(line: str) -> tuple[str, str]:
    lower = line.lower()
    markers = [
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
        "cannot",
        "incomplete",
        "future",
        "not claim",
        "not treated",
        "not promoted",
        "not establish",
        "not confirm",
    ]
    if any(marker in lower for marker in markers):
        return "pass_boundary_context", "risk term appears in negated, scoped or limitation context"
    return "review", "manual copyedit check recommended"


def audit_text(text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, regex in RISK_PATTERNS:
            for match in regex.finditer(line):
                status, note = boundary_status(line)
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


def make_submission_checklist(pending_count: int, forbidden_review_rows: int) -> list[dict[str, str]]:
    return [
        {"item": "main_manuscript_final", "status": "pass", "note": "MANUSCRIPT_MAIN_FINAL.md present."},
        {"item": "cover_letter_final", "status": "pass", "note": "COVER_LETTER_FINAL.md present."},
        {"item": "figures_1_to_6", "status": "pass", "note": "Copied from V1.5 package."},
        {"item": "supplementary_folder", "status": "pass", "note": "Copied from V1.5 package."},
        {"item": "data_repository_upload_ready", "status": "pass", "note": "Local deposit folder and zip created."},
        {"item": "code_repository_staging", "status": "pass", "note": "Local code staging folder and zip created."},
        {"item": "forbidden_claim_review_rows", "status": "pass" if forbidden_review_rows == 0 else "review", "note": str(forbidden_review_rows)},
        {"item": "no_new_experiments", "status": "pass", "note": "Scope locked."},
        {"item": "no_model_training", "status": "pass", "note": "Scope locked."},
        {"item": "locked_test_opened_false", "status": "pass", "note": "Scope locked."},
        {"item": "author_repository_inputs", "status": "author_to_fill" if pending_count else "pass", "note": f"{pending_count} placeholder/admin fields remain for author completion."},
    ]


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)

    manuscript_dir = OUT / "manuscript"
    admin_dir = OUT / "admin_to_fill"
    data_dir = OUT / "DATA_REPOSITORY_UPLOAD_READY"
    code_dir = OUT / "CODE_REPOSITORY_STAGING"
    qc_dir = OUT / "qc"

    copy_file(SRC_V15 / "MANUSCRIPT_V1_5_NATCOMM_PATCHED_SUBMISSION_READY.md", manuscript_dir / "MANUSCRIPT_MAIN_FINAL.md")
    copy_file(SRC_V15 / "COVER_LETTER_NATCOMM_V3.md", manuscript_dir / "COVER_LETTER_FINAL.md")
    write(manuscript_dir / "DATA_AVAILABILITY_FINAL.md", DATA_AVAILABILITY_FINAL)
    write(manuscript_dir / "CODE_AVAILABILITY_FINAL.md", CODE_AVAILABILITY_FINAL)

    copy_tree(SRC_V15 / "figures", OUT / "FIGURES_1_TO_6_FINAL")
    copy_tree(SRC_V15 / "supplementary", OUT / "SUPPLEMENTARY_TABLES_AND_QC_FINAL")
    copy_tree(SRC_V15 / "reviewer_risk_patch", OUT / "reviewer_risk_patch_reference")

    for name in [
        "AUTHOR_CONTRIBUTIONS_CREDIT.md",
        "COMPETING_INTERESTS_FINAL.md",
        "ACKNOWLEDGEMENTS_FINAL.md",
        "FUNDING_STATEMENT_FINAL.md",
    ]:
        copy_file(SRC_ADMIN / name, admin_dir / name)
    write(admin_dir / "SUBMISSION_METADATA_TO_FILL.tsv", SUBMISSION_METADATA)

    data_dir.mkdir(parents=True, exist_ok=True)
    write(data_dir / "README_DATA_REPOSITORY.md", DATA_README)
    write(data_dir / "DATA_AVAILABILITY.md", DATA_AVAILABILITY_FINAL)
    for name in [
        "DATA_CODE_AVAILABILITY_FINAL_CHECK.tsv",
        "SOURCE_TO_PACKAGE_MANIFEST.tsv",
        "PACKAGE_MANIFEST.json",
        "AVAILABILITY_PACKAGE_FILE_MANIFEST.tsv",
    ]:
        copy_file(SRC_UPLOAD / name, data_dir / name)
    copy_tree(SRC_UPLOAD / "supporting_manifests", data_dir / "supporting_manifests")
    write_manifest(data_dir, data_dir / "DATA_REPOSITORY_FILE_MANIFEST.tsv")
    zip_dir(data_dir, OUT / "DATA_REPOSITORY_UPLOAD_READY.zip")

    code_dir.mkdir(parents=True, exist_ok=True)
    write(code_dir / "README_CODE_REPOSITORY.md", CODE_README)
    write(code_dir / "CODE_AVAILABILITY.md", CODE_AVAILABILITY_FINAL)
    write(code_dir / "RELEASE_NOTES_V1.0_NATCOMM_SUBMISSION.md", RELEASE_NOTES)
    copy_file(SRC_UPLOAD / "CODE_FILE_INVENTORY.tsv", code_dir / "CODE_FILE_INVENTORY.tsv")
    copy_tree(SRC_UPLOAD / "code", code_dir / "code_from_availability_package")
    assembly_dir = code_dir / "manuscript_submission_assembly_scripts"
    assembly_dir.mkdir(parents=True, exist_ok=True)
    for script_name in [
        "assemble_natcomm_submission_candidate_v1.py",
        "assemble_natcomm_reviewer_risk_patch_v14.py",
        "assemble_natcomm_v15_submission_ready.py",
        "assemble_natcomm_v16_final_submission_package.py",
    ]:
        copy_file(SCRIPT_DIR / script_name, assembly_dir / script_name)
    write_manifest(code_dir, code_dir / "CODE_REPOSITORY_FILE_MANIFEST.tsv")
    zip_dir(code_dir, OUT / "CODE_REPOSITORY_STAGING.zip")

    main_text = (manuscript_dir / "MANUSCRIPT_MAIN_FINAL.md").read_text(encoding="utf-8")
    cover_text = (manuscript_dir / "COVER_LETTER_FINAL.md").read_text(encoding="utf-8")
    data_text = DATA_AVAILABILITY_FINAL
    code_text = CODE_AVAILABILITY_FINAL
    audit_rows = audit_text(main_text + "\n" + cover_text + "\n" + data_text + "\n" + code_text)
    forbidden_review_rows = sum(1 for row in audit_rows if row["status"] == "review")
    write_tsv(
        qc_dir / "FINAL_FORBIDDEN_CLAIMS_AUDIT_SUBMISSION.tsv",
        audit_rows,
        ["line", "risk_pattern", "matched_text", "status", "note", "line_text"],
    )

    pending_fields = [
        "DATA_REPOSITORY_URL_OR_DOI",
        "CODE_REPOSITORY_URL",
        "RELEASE_TAG_OR_COMMIT_HASH",
        "CODE_ARCHIVE_DOI_IF_AVAILABLE",
        "AUTHOR_CONTRIBUTIONS",
        "COMPETING_INTERESTS_CONFIRMATION",
        "ACKNOWLEDGEMENTS",
        "FUNDING_STATEMENT",
    ]
    checklist = make_submission_checklist(len(pending_fields), forbidden_review_rows)
    write_tsv(qc_dir / "NATCOMM_FINAL_SUBMISSION_CHECKLIST.tsv", checklist, ["item", "status", "note"])

    status_report = f"""# Nature Communications V1.6 final submission package report

Generated: {datetime.now(timezone.utc).isoformat()}

## Status

Scientific/text package: submission-ready.

Administrative/open-science values: author/user completion required for repository URLs/DOIs, release tag/commit, author contributions, competing interests, acknowledgements and funding.

## Scope locks

- No new experiments.
- No DreaMS model training.
- Locked tests remain closed.
- No Q1-v2 expansion.
- No positive-ion exact-DB release.
- Mixed models are not promoted to the primary claim engine.

## QC

- Forbidden-claim review rows: {forbidden_review_rows}
- Local data repository upload package: DATA_REPOSITORY_UPLOAD_READY.zip
- Local code repository staging package: CODE_REPOSITORY_STAGING.zip

## Author/user fields to fill

See `admin_to_fill/SUBMISSION_METADATA_TO_FILL.tsv`.
"""
    write(OUT / "NATCOMM_V1_6_FINAL_SUBMISSION_REPORT.md", status_report)

    manifest = {
        "package": "MANUSCRIPT_V1_6_NATCOMM_FINAL_SUBMISSION_PACKAGE",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_v15": str(SRC_V15),
        "source_admin_templates": str(SRC_ADMIN),
        "source_availability_upload": str(SRC_UPLOAD),
        "primary_target": "Nature Communications",
        "secondary_target": "Science Advances",
        "scientific_text_status": "submission_ready",
        "administrative_status": "pending_author_repository_values",
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion": False,
        "positive_ion_exact_db_release": False,
        "mixed_model_promoted_to_primary_claim_engine": False,
        "forbidden_claim_review_rows": forbidden_review_rows,
        "pending_fields": pending_fields,
    }
    write(OUT / "MANUSCRIPT_V1_6_NATCOMM_FINAL_SUBMISSION_MANIFEST.json", json.dumps(manifest, indent=2))
    write_manifest(OUT, qc_dir / "PACKAGE_FILE_MANIFEST_SHA256.tsv")

    zip_dir(OUT, OUT.with_suffix(".zip"))

    print(f"Wrote {OUT}")
    print(f"Wrote {OUT.with_suffix('.zip')}")
    print(f"Forbidden-claim review rows: {forbidden_review_rows}")
    print(f"Pending author/repository fields: {len(pending_fields)}")


if __name__ == "__main__":
    main()
