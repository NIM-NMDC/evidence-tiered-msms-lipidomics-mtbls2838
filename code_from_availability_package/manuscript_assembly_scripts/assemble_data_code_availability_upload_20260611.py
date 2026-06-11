from __future__ import annotations

import csv
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(r"E:\Claude")
OUT = ROOT / "generated_libraries" / "DATA_CODE_AVAILABILITY_UPLOAD_20260611"
FREEZE = ROOT / "generated_libraries" / "MANUSCRIPT_REPRODUCIBILITY_FREEZE_20260610"
V06 = ROOT / "generated_libraries" / "MANUSCRIPT_V0_6_PRE_SUBMISSION_QC"
TOOLS = ROOT / "A4" / "MTBLS2838" / "AI-Usable" / "tools" / "build_training_source_inventory"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def write_tsv(path: Path, rows: list[dict[str, str]], fieldnames: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, delimiter="\t", fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def read_tsv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_file(src: Path, dst: Path) -> Path | None:
    if not src.exists():
        return None
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return dst


def data_availability_text() -> str:
    return """# Data Availability

The source study analysed in this manuscript is available from MetaboLights under accession MTBLS2838. The manuscript does not introduce a new raw-data accession. It reanalyses MTBLS2838 using a latest-LSH representative MS/MS query layer and derived evidence-tiered outputs.

The data required to interpret, verify and extend the manuscript are separated into three groups:

1. Public source data: the original MTBLS2838 study and its associated public metadata should be accessed through MetaboLights.
2. Derived manuscript data: claim-evidence matrices, statistical-closure summaries, figure/source manifests, Q1 abundance-anchoring summaries, parser-correction manifests and DreaMS model-scope tables are included in this availability package or listed in the accompanying manifests.
3. Restricted or permission-pending diagnostic data: some full-face spectral-library diagnostics and source-library-derived full faces are not redistributed here because their source permissions remain pending or because the files are large derived diagnostics. These diagnostics are not required for the manuscript's main claims. Where relevant, the manuscript reports public-only subsets or aggregate diagnostic summaries and records the restriction in `supporting_manifests/source_license_summary.tsv`.

No manuscript claim depends on releasing a DreaMS model, opening a locked test, positive-ion exact-DB release, Q1-v2 expansion or restricted full-face DreaMS diagnostics. Candidate lipid evidence, Q1 abundance anchoring and DreaMS outputs are interpreted only within the evidence boundaries stated in the manuscript and Supplementary Information.

Before journal submission, replace this paragraph with the final repository/DOI statement for this upload package, for example: "Derived data and reproducibility manifests have been deposited in [repository] under accession/DOI [identifier]. Restricted source-library artifacts are available only where licensing permits; public-only benchmark subsets and aggregate summaries are provided with the article."
"""


def code_availability_text() -> str:
    return """# Code Availability

Custom scripts used for the manuscript are provided in the `code/` directory of this upload package and are indexed in `CODE_FILE_INVENTORY.tsv`. These include manuscript assembly scripts, figure/QC package builders and the core analysis runner scripts listed in the reproducibility freeze code manifest.

The manuscript-assembly scripts read frozen evidence tables and write manuscript, figure-QC, supplement-index and availability artifacts. They do not run new experiments, train DreaMS models, open locked tests, start Q1-v2 expansion or change scientific claim boundaries.

The full project code tree remains in the MTBLS2838 AI-usable project workspace and should be deposited in a public repository before publication. The final manuscript should include the public repository URL, release tag or commit hash and archive DOI if available.

Before journal submission, replace this paragraph with the final code repository statement, for example: "Custom code used to generate the analyses and manuscript figures has been deposited at [repository URL] and archived at [DOI]. The submitted version corresponds to release [tag/commit]."
"""


def readme_text() -> str:
    return """# Data and Code Availability Upload Package

This clean package is prepared for the manuscript "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification".

It contains the manuscript-facing Data Availability and Code Availability statements, reproducibility manifests, selected supporting tables and custom scripts needed to document how the manuscript artifacts were generated.

## What is included

- `DATA_AVAILABILITY.md`: journal-ready Data Availability draft with repository placeholders.
- `CODE_AVAILABILITY.md`: journal-ready Code Availability draft with repository placeholders.
- `DATA_CODE_AVAILABILITY_FINAL_CHECK.tsv`: items that are complete or require author input.
- `supporting_manifests/`: data, code, parameter, figure, source/license and claim-boundary manifests.
- `code/`: selected custom scripts copied from the project tree.
- `AVAILABILITY_PACKAGE_FILE_MANIFEST.tsv`: file-level manifest for this upload folder.
- `SHA256SUMS.tsv`: checksums for files in this upload folder.

## What is not included

- No new experiments.
- No DreaMS model weights.
- No opened locked-test outputs.
- No positive-ion exact-DB release artifacts.
- No Q1-v2 outputs.
- No restricted full-face spectral-library data unless represented by public/aggregate manifests.

## Author-side placeholders before submission

- Add the final public data repository URL or DOI.
- Add the final code repository URL, release tag or commit hash.
- Confirm any license-sensitive source-library restrictions in the manuscript Data Availability statement.
"""


def source_manifest_rows() -> list[dict[str, str]]:
    return [
        {
            "package_file": "DATA_AVAILABILITY.md",
            "source_file": str(V06 / "DATA_AVAILABILITY_STATEMENT_V0_6.md"),
            "role": "journal data availability draft, revised for upload package",
        },
        {
            "package_file": "CODE_AVAILABILITY.md",
            "source_file": str(V06 / "CODE_AVAILABILITY_STATEMENT_V0_6.md"),
            "role": "journal code availability draft, revised for upload package",
        },
        {
            "package_file": "supporting_manifests/data_manifest.tsv",
            "source_file": str(FREEZE / "data_manifest.tsv"),
            "role": "frozen data artifact manifest",
        },
        {
            "package_file": "supporting_manifests/code_manifest.tsv",
            "source_file": str(FREEZE / "code_manifest.tsv"),
            "role": "frozen code artifact manifest",
        },
        {
            "package_file": "supporting_manifests/source_license_summary.tsv",
            "source_file": str(FREEZE / "source_license_summary.tsv"),
            "role": "source/license boundary summary",
        },
    ]


def copy_supporting_manifests() -> list[Path]:
    copied: list[Path] = []
    files = [
        (FREEZE / "data_manifest.tsv", OUT / "supporting_manifests" / "data_manifest.tsv"),
        (FREEZE / "code_manifest.tsv", OUT / "supporting_manifests" / "code_manifest.tsv"),
        (FREEZE / "parameter_manifest.yaml", OUT / "supporting_manifests" / "parameter_manifest.yaml"),
        (FREEZE / "figure_manifest.tsv", OUT / "supporting_manifests" / "figure_manifest.tsv"),
        (FREEZE / "source_license_summary.tsv", OUT / "supporting_manifests" / "source_license_summary.tsv"),
        (FREEZE / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv", OUT / "supporting_manifests" / "MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv"),
        (FREEZE / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md", OUT / "supporting_manifests" / "MANUSCRIPT_STATISTICAL_CLOSURE_V1.md"),
        (FREEZE / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv", OUT / "supporting_manifests" / "Supplementary_Table_DreaMS_paper_class_model_scope.tsv"),
        (FREEZE / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv", OUT / "supporting_manifests" / "Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv"),
        (V06 / "Supplementary_Table_S6_Parser_correction_audit_manifest.tsv", OUT / "supporting_manifests" / "Supplementary_Table_S6_Parser_correction_audit_manifest.tsv"),
        (V06 / "SUPPLEMENTARY_TABLES_FINAL_INDEX_V0_6.tsv", OUT / "supporting_manifests" / "SUPPLEMENTARY_TABLES_FINAL_INDEX_V0_6.tsv"),
        (V06 / "FINAL_FORBIDDEN_CLAIMS_AUDIT.tsv", OUT / "supporting_manifests" / "FINAL_FORBIDDEN_CLAIMS_AUDIT.tsv"),
    ]
    for src, dst in files:
        copied_file = copy_file(src, dst)
        if copied_file:
            copied.append(copied_file)
    return copied


def copy_code_files() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    copied: list[Path] = []

    manifest_rows = read_tsv(FREEZE / "code_manifest.tsv")
    for row in manifest_rows:
        src = Path(row.get("path", ""))
        if not src.exists() or src.suffix.lower() != ".py":
            continue
        artifact_id = row.get("artifact_id", src.stem)
        dst = OUT / "code" / "core_analysis_scripts" / f"{artifact_id}__{src.name}"
        copied_file = copy_file(src, dst)
        if copied_file:
            copied.append(copied_file)
            rows.append(
                {
                    "artifact_id": artifact_id,
                    "package_path": str(copied_file.relative_to(OUT)),
                    "source_path": str(src),
                    "role": row.get("role", ""),
                    "sha256": sha256(copied_file),
                }
            )

    for src in sorted(TOOLS.glob("assemble_manuscript_v*.py")):
        dst = OUT / "code" / "manuscript_assembly_scripts" / src.name
        copied_file = copy_file(src, dst)
        if copied_file:
            copied.append(copied_file)
            rows.append(
                {
                    "artifact_id": src.stem,
                    "package_path": str(copied_file.relative_to(OUT)),
                    "source_path": str(src),
                    "role": "manuscript assembly / availability package script",
                    "sha256": sha256(copied_file),
                }
            )

    self_src = TOOLS / "assemble_data_code_availability_upload_20260611.py"
    copied_file = copy_file(self_src, OUT / "code" / "manuscript_assembly_scripts" / self_src.name)
    if copied_file:
        rows.append(
            {
                "artifact_id": self_src.stem,
                "package_path": str(copied_file.relative_to(OUT)),
                "source_path": str(self_src),
                "role": "data/code availability upload package assembler",
                "sha256": sha256(copied_file),
            }
        )

    return rows


def availability_check_rows() -> list[dict[str, str]]:
    return [
        {"item": "source study accession", "status": "complete", "detail": "MTBLS2838 named in DATA_AVAILABILITY.md"},
        {"item": "derived data manifest", "status": "complete", "detail": "supporting_manifests/data_manifest.tsv"},
        {"item": "code manifest", "status": "complete", "detail": "supporting_manifests/code_manifest.tsv and CODE_FILE_INVENTORY.tsv"},
        {"item": "source/license caveat", "status": "complete", "detail": "supporting_manifests/source_license_summary.tsv"},
        {"item": "DreaMS non-release boundary", "status": "complete", "detail": "availability text states no claim depends on DreaMS release or locked test"},
        {"item": "public repository URL", "status": "author_input_required", "detail": "replace placeholder before submission"},
        {"item": "archive DOI", "status": "author_input_required", "detail": "add Zenodo/Figshare/Dryad/other DOI if minted"},
        {"item": "code release tag / commit", "status": "author_input_required", "detail": "add final tag or commit hash before submission"},
    ]


def package_manifest_rows() -> list[dict[str, str]]:
    rows = []
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name not in {"AVAILABILITY_PACKAGE_FILE_MANIFEST.tsv", "SHA256SUMS.tsv"}:
            rows.append(
                {
                    "relative_path": str(path.relative_to(OUT)),
                    "bytes": str(path.stat().st_size),
                    "sha256": sha256(path),
                }
            )
    return rows


def write_package_manifest() -> None:
    rows = package_manifest_rows()
    write_tsv(OUT / "AVAILABILITY_PACKAGE_FILE_MANIFEST.tsv", rows)
    write_tsv(OUT / "SHA256SUMS.tsv", [{"sha256": r["sha256"], "relative_path": r["relative_path"]} for r in rows])
    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "package": str(OUT),
        "phase": "data_code_availability_upload",
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion_started": False,
        "positive_ion_exact_db_release": False,
        "contents": rows,
    }
    write_text(OUT / "PACKAGE_MANIFEST.json", json.dumps(payload, indent=2, ensure_ascii=False))


def main() -> int:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)

    write_text(OUT / "README_UPLOAD_PACKAGE.md", readme_text())
    write_text(OUT / "DATA_AVAILABILITY.md", data_availability_text())
    write_text(OUT / "CODE_AVAILABILITY.md", code_availability_text())
    write_tsv(OUT / "DATA_CODE_AVAILABILITY_FINAL_CHECK.tsv", availability_check_rows())
    write_tsv(OUT / "SOURCE_TO_PACKAGE_MANIFEST.tsv", source_manifest_rows())

    copy_supporting_manifests()
    code_rows = copy_code_files()
    write_tsv(OUT / "CODE_FILE_INVENTORY.tsv", code_rows)

    write_package_manifest()
    print(json.dumps({"output_dir": str(OUT), "files": len(list(OUT.rglob('*')))}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
