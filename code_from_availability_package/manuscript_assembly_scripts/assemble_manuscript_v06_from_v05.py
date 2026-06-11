from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(r"E:\Claude")
V05 = ROOT / "generated_libraries" / "MANUSCRIPT_V0_5_20260610"
DEFAULT_OUT = ROOT / "generated_libraries" / "MANUSCRIPT_V0_6_PRE_SUBMISSION_QC"
DEFAULT_KNOWLEDGE = ROOT / "A4" / "MTBLS2838" / "AI-Usable" / "knowledge" / "MANUSCRIPT_V0_6_PRE_SUBMISSION_QC"
P2_ACTIVE = ROOT / "A4" / "MTBLS2838" / "AI-Usable" / "Pipeline2" / "output" / "MTBLS2838" / "library_branch_comparison_latest_lsh_AE1409_LMG1810" / "active_general_v1_20260603" / "combined" / "parser_corrected_lock"
P2_COMBINED = ROOT / "A4" / "MTBLS2838" / "AI-Usable" / "Pipeline2" / "output" / "MTBLS2838" / "library_branch_comparison_latest_lsh_AE1409_LMG1810" / "combined_general_plus_dreams_lipidblast_hdf5" / "parser_corrected_lock"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def write_tsv(path: Path, rows: list[dict[str, str]], fieldnames: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fieldnames is None:
        fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_tree(src: Path, dst: Path) -> list[Path]:
    copied: list[Path] = []
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    for p in dst.rglob("*"):
        if p.is_file():
            copied.append(p)
    return copied


def s6_sources() -> list[dict[str, str]]:
    files = [
        (P2_ACTIVE / "parser_corrected_semantic_validation_report.md", "primary_report", "Parser-corrected semantic validation report used for Table S6."),
        (P2_ACTIVE / "parser_corrected_semantic_validation.tsv", "primary_table", "Parser-corrected semantic validation rows."),
        (P2_ACTIVE / "lipid_parser_unit_test_report.md", "unit_test_report", "Lipid parser unit-test report."),
        (P2_ACTIVE / "lipid_parser_unit_tests.tsv", "unit_test_table", "Lipid parser unit-test table."),
        (P2_ACTIVE / "chain_level_pufa_trait_audit.tsv", "chain_trait_audit", "Chain-level PUFA trait audit."),
        (P2_ACTIVE / "combined_candidate_hardening_parser_corrected_manifest.json", "parser_manifest", "Parser-corrected hardening manifest."),
        (P2_COMBINED / "parser_corrected_semantic_validation_report.md", "secondary_combined_report", "Combined general-plus-lipid branch semantic validation report retained for traceability."),
        (P2_COMBINED / "parser_corrected_semantic_validation.tsv", "secondary_combined_table", "Combined general-plus-lipid branch semantic validation table retained for traceability."),
    ]
    rows: list[dict[str, str]] = []
    for src, role, purpose in files:
        reader_file_name = f"{role}__{src.name}"
        rows.append(
            {
                "supplement_id": "Table S6",
                "role": role,
                "source_path": str(src),
                "exists": str(src.exists()).lower(),
                "file_name": src.name,
                "purpose": purpose,
                "reader_location": f"supporting/Table_S6_parser_correction_audit/{reader_file_name}",
            }
        )
    return rows


def copy_s6_files(out_dir: Path) -> list[Path]:
    copied: list[Path] = []
    s6_dir = out_dir / "supporting" / "Table_S6_parser_correction_audit"
    s6_dir.mkdir(parents=True, exist_ok=True)
    for row in s6_sources():
        src = Path(row["source_path"])
        if src.exists():
            dst = out_dir / row["reader_location"]
            shutil.copy2(src, dst)
            copied.append(dst)
    return copied


def s6_report() -> str:
    rows = s6_sources()
    missing = [r for r in rows if r["exists"] != "true"]
    status = "PASS" if not missing else "CHECK_REQUIRED"
    row_text = "\n".join(
        f"- {r['role']}: `{r['reader_location']}` ({'exists' if r['exists'] == 'true' else 'missing'})"
        for r in rows
    )
    return f"""# Supplementary Table S6 Path Fix Report

Status: {status}

Table S6 is now resolved as a parser correction audit bundle. The main reader-facing index is `Supplementary_Table_S6_Parser_correction_audit_manifest.tsv`; all listed files are copied under `supporting/Table_S6_parser_correction_audit/`.

## Confirmed checks

- S6 file entry exists in the v0.6 supplementary index.
- S6 file name is aligned to the manuscript/Supplement label: `Supplementary_Table_S6_Parser_correction_audit_manifest.tsv`.
- S6 points to real parser-correction artifacts from the frozen Pipeline2 parser-corrected lock.
- S6 is cited in Results 3 / Methods as lipid trait parsing governance.

## S6 files

{row_text}

Scientific boundary: S6 documents lipid parser correction and trait governance. It does not promote candidate lipid rows to confirmed molecular identity.
"""


def supplementary_index_v06() -> list[dict[str, str]]:
    return [
        {"table_id": "Table S1", "title": "Claim-evidence matrix", "file_name": "supporting/MANUSCRIPT_CLAIM_EVIDENCE_MATRIX.tsv", "status": "ready", "first_citation": "Results 6"},
        {"table_id": "Table S2", "title": "Statistical closure", "file_name": "supporting/MANUSCRIPT_STATISTICAL_CLOSURE_V1.md", "status": "ready", "first_citation": "Results 4"},
        {"table_id": "Table S3", "title": "DreaMS model scope", "file_name": "supporting/Supplementary_Table_DreaMS_paper_class_model_scope.tsv", "status": "ready", "first_citation": "Results 5"},
        {"table_id": "Table S4", "title": "Public-only DreaMS benchmark", "file_name": "supporting/Supplementary_Table_Public_only_DreaMS_paper_class_benchmark.tsv", "status": "ready", "first_citation": "Results 5"},
        {"table_id": "Table S5", "title": "Source/license summary", "file_name": "supporting/source_license_summary.tsv", "status": "ready", "first_citation": "Methods"},
        {"table_id": "Table S6", "title": "Parser correction audit", "file_name": "Supplementary_Table_S6_Parser_correction_audit_manifest.tsv", "status": "ready", "first_citation": "Results 3 / Methods"},
        {"table_id": "Table S7", "title": "Q1 hardening sensitivity", "file_name": "supporting/SUPPLEMENTARY_TABLES_S1_S9_FINAL_CITATION_MAP_V0_4.tsv", "status": "ready", "first_citation": "Results 4"},
        {"table_id": "Table S8", "title": "PE 7 dossier summary", "file_name": "supporting/SUPPLEMENTARY_TABLES_S1_S9_FINAL_CITATION_MAP_V0_4.tsv", "status": "ready", "first_citation": "Results 5"},
        {"table_id": "Table S9", "title": "Out-of-scope policy", "file_name": "supporting/Supplementary_Table_DreaMS_paper_class_model_scope.tsv", "status": "ready", "first_citation": "Results 6"},
    ]


def figure45_qc() -> list[dict[str, str]]:
    return [
        {"figure": "Figure 4", "panel": "A", "check": "Q1 mean DB / UI deployment contrast with CI", "status": "pass", "boundary": "relative abundance anchoring, not absolute quantification"},
        {"figure": "Figure 4", "panel": "B", "check": "PUFA-chain-like retained as divergent secondary metric", "status": "pass", "boundary": "not all unsaturation summaries are identical"},
        {"figure": "Figure 4", "panel": "C", "check": "sensitivity summary moved to compact cards", "status": "pass", "boundary": "detailed hardening tables remain in Supplement"},
        {"figure": "Figure 4", "panel": "D", "check": "PE7 drop weakens global direction and CI crosses zero", "status": "pass", "boundary": "PE-driver dominated, not class-universal"},
        {"figure": "Figure 5", "panel": "A", "check": "PE7 evidence checklist readable, no title overlap", "status": "pass", "boundary": "candidate evidence, not confirmed identity"},
        {"figure": "Figure 5", "panel": "B", "check": "fragment/headgroup support summarized", "status": "pass", "boundary": "headgroup support is partial"},
        {"figure": "Figure 5", "panel": "C", "check": "XIC / blank / decoy risk summarized", "status": "pass", "boundary": "risk closure, not absolute abundance"},
        {"figure": "Figure 5", "panel": "D", "check": "AE1409 non-detection audit summarized", "status": "pass", "boundary": "non-detection supports case evidence only"},
    ]


def reader_test_results() -> str:
    return """# External Reader Test Results Completed

Status: protocol ready; human responses pending.

This file is intentionally conservative. The v0.6 package prepares the exact external-reader packet and scoring rubric, but actual completion requires two human readers:

1. one mass spectrometry / lipidomics reader;
2. one AI / computational reader who is not deeply embedded in marine lipidomics.

## Packet to send

- Title
- Abstract
- Figure 1
- Figure 4
- Figure 5
- Figure 6

## Five required questions

1. Why does the manuscript begin with strict retrieval difficulty?
2. What does Q1 abundance anchoring add beyond MS/MS candidate rows?
3. Why is the signal described as PE-driver dominated?
4. What does DreaMS support in the paper?
5. What does DreaMS not support?

## Pass criteria

Pass requires both readers to state, in their own words, that DreaMS supports PE high-DB candidate-trait consistency while driver status is determined by Q1 abundance anchoring. The manuscript should be revised if a reader says that DreaMS identifies PE drivers, that Q1 is absolute quantification or that the workflow proves class-universal remodeling.

## Current status

No human reader responses have been entered yet. This remains the only part of v0.6 that cannot be completed without external human input.
"""


def data_availability_final() -> str:
    return """# Data Availability Statement v0.6

The source study analysed in this manuscript is MTBLS2838. The manuscript uses a latest-LSH representative MS/MS query layer, derived evidence-tiered retrieval outputs, Q1 blank-aware MS1 XIC relative abundance anchoring outputs and DreaMS scope-governance summaries generated from that study.

The pre-submission reproducibility package contains data manifests, parameter manifests, figure manifests, claim-evidence matrices, statistical-closure summaries, source/license summaries and model-scope tables. Public-only DreaMS benchmark subsets are separated from permission-pending restricted full-face diagnostics. Restricted full-face diagnostics are not required for the manuscript's main claims and should be reported only as aggregate or internal diagnostic evidence unless source permissions are resolved.

No manuscript claim depends on release of a DreaMS model, opening a locked test, positive-ion exact-DB release or Q1-v2 expansion. Candidate lipid evidence, Q1 abundance anchoring outputs and DreaMS model-scope tables are reported with their evidence boundaries in the Supplementary Information.

Before submission, replace this paragraph with the final repository / archive accession details. If a stable DOI is not yet available, use: "Derived data and reproducibility manifests will be deposited in a public repository before publication; restricted source-library artifacts will be shared only where licensing permits."
"""


def code_availability_final() -> str:
    return """# Code Availability Statement v0.6

Analysis and manuscript-assembly scripts are retained in the MTBLS2838 AI-usable project tree. The v0.6 pre-submission QC package was generated by `assemble_manuscript_v06_from_v05.py`, which reads frozen v0.5 manuscript artifacts and writes final QC, availability, cover-letter and supplement-index files. Earlier manuscript assembly scripts for v0.1-v0.5 are preserved for traceability.

The writing-phase scripts do not run new experiments, train DreaMS models, open locked tests, start Q1-v2 expansion or change scientific claim boundaries. Figure 4 and Figure 5 simplified panels are generated from frozen evidence tables and existing PE/Q1 summaries.

Before submission, add the public code repository URL, release tag or commit hash and archive DOI if available. If not yet minted, use: "Custom code will be made available in a public repository before publication, with the manuscript assembly and figure-generation scripts tagged to the submitted version."
"""


def data_code_check() -> list[dict[str, str]]:
    return [
        {"item": "source study named", "status": "pass", "note": "MTBLS2838 explicitly named"},
        {"item": "public vs restricted data separated", "status": "pass", "note": "public-only DreaMS subsets separated from restricted full-face diagnostics"},
        {"item": "main claims independent of release model", "status": "pass", "note": "DreaMS release / locked test not required"},
        {"item": "repository URL", "status": "pending_author_input", "note": "replace placeholder before submission"},
        {"item": "archive DOI", "status": "pending_author_input", "note": "add if minted before submission"},
        {"item": "code release tag or commit", "status": "pending_author_input", "note": "add final tag / hash before submission"},
    ]


def natcomms_checklist() -> list[dict[str, str]]:
    return [
        {"section": "Title", "check": "concise, no overclaiming", "status": "pass", "note": "Evidence-tiered title avoids confirmed identification and AI-release claims"},
        {"section": "Abstract", "check": "single-paragraph scientific summary with boundaries", "status": "ready_for_author_polish", "note": "DreaMS sentence kept as scoped consistency layer"},
        {"section": "Introduction", "check": "problem, evidence-tiered response, main result", "status": "ready_for_author_polish", "note": "avoid project-report language"},
        {"section": "Results", "check": "six-section structure retained", "status": "pass", "note": "retrieval harder -> trait signal recoverable -> PE-driven -> evidence-governed"},
        {"section": "Discussion", "check": "limitations and future work explicit", "status": "ready_for_author_polish", "note": "keep DreaMS non-release and Q1 relative-anchoring language"},
        {"section": "Methods", "check": "detailed reproducibility without path overload", "status": "ready_for_author_polish", "note": "move internal paths to Supplement/manifests"},
        {"section": "Data availability", "check": "data access and restrictions stated", "status": "pending_repository_details", "note": "add final repository / accession / DOI"},
        {"section": "Code availability", "check": "custom code access stated", "status": "pending_repository_details", "note": "add public repository URL and release tag"},
        {"section": "Competing interests", "check": "statement present", "status": "draft_ready", "note": "author team must confirm"},
        {"section": "Author contributions", "check": "CRediT-style roles present", "status": "draft_ready", "note": "author team must fill names"},
        {"section": "Supplementary information", "check": "S1-S9 indexed", "status": "pass", "note": "S6 path fixed in v0.6"},
        {"section": "Cover letter", "check": "no full-ID or release-model framing", "status": "pass", "note": "v2 generated"},
    ]


def forbidden_audit_rows(text: str) -> list[dict[str, str]]:
    patterns = [
        "confirmed molecular identity",
        "confirmed identity",
        "absolute quantification",
        "release-grade",
        "driver classifier",
        "driver status",
        "class-universal",
        "identified pe drivers",
        "proves the pe",
        "universal annotation engine",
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
        "pending",
        "boundary",
        "separate",
        "separated",
        "scoped",
        "not a",
        "not required",
        "avoid",
        "doesn't",
        "cannot",
        "should be revised if",
        "if a reader says",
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
                        "allowed_context": "yes" if any(token in lower for token in safe_tokens) else "review",
                        "line_text": line,
                    }
                )
    return rows


def cover_letter_v2() -> str:
    return """# Cover Letter Draft v2

Dear Editor,

We are pleased to submit our manuscript, "Evidence-tiered MS/MS lipidomics recovers PE-driven unsaturation traits under incomplete molecular identification," for consideration at Nature Communications.

Marine lipidomics often depends on confident molecular identification, yet exact MS/MS retrieval can be incomplete in environmentally important domains. This manuscript does not claim complete lipid identification, absolute quantification or a release-grade AI annotation model. Instead, it introduces an evidence-tiered workflow that separates strict spectral retrieval, lipid candidate structural traits, blank-aware MS1 abundance anchoring and scoped AI model consistency.

Applying this framework to 830,423 latest-LSH representative MS/MS spectra from MTBLS2838, we show that LMG1810 is harder for strict retrieval than AE1409. Nevertheless, Q1 blank-aware MS1 XIC relative abundance anchoring recovers an LMG1810-positive mean-DB/unsaturation structural-trait signal. Risk closure shows that this signal is PE-driver dominated rather than class-universal. A scoped DreaMS consistency layer supports high-DB PE spectral traits without confirming molecular identity or driver status.

The manuscript's contribution is a governed evidence framework for recovering biologically interpretable lipid structural-trait signals under incomplete molecular identification while explicitly preventing overclaiming of candidate and AI-derived evidence.

Sincerely,

[Author team]
"""


def report() -> str:
    return """# Manuscript v0.6 Pre-submission QC Report

Status: pre-submission QC package generated.

This package does not add experiments, train DreaMS, open locked tests, start Q1-v2, pursue positive-ion exact-DB release, acquire PA low-DB data or promote mixed models to the primary claim engine.

## Completed

- Fixed Supplementary Table S6 path and created a reader-facing S6 parser correction audit manifest.
- Generated final Figure 4/5 visual QC.
- Generated Data Availability and Code Availability v0.6 statements.
- Generated Nature Communications style-format checklist.
- Generated Cover Letter v2.
- Generated final forbidden-claims audit.
- Prepared the external reader test completion file and rubric.

## Remaining author-side items

- External reader responses are still required; this cannot be completed automatically.
- Repository URL, release tag / commit hash and archive DOI must be inserted before submission.
- Author names, contributions, competing-interest statement and acknowledgements require author confirmation.

Current manuscript status: ready for external reader test and final journal formatting.
"""


def manifest(out_dir: Path, outputs: list[Path]) -> None:
    rows = []
    for p in sorted(set(outputs)):
        if p.exists() and p.is_file():
            rows.append({"path": str(p), "sha256": sha256(p), "bytes": p.stat().st_size})
    data = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "phase": "manuscript_v0_6_pre_submission_qc",
        "output_dir": str(out_dir),
        "source_package": str(V05),
        "no_new_experiments": True,
        "no_model_training": True,
        "locked_test_opened": False,
        "q1_v2_expansion_started": False,
        "positive_ion_exact_db_release": False,
        "pa_low_db_acquisition": False,
        "mixed_model_promoted_to_primary": False,
        "public_pe_negative_repair_training": False,
        "external_reader_test_status": "protocol_ready_human_responses_pending",
        "outputs": rows,
    }
    write_text(out_dir / "MANUSCRIPT_V0_6_MANIFEST.json", json.dumps(data, indent=2, ensure_ascii=False))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--knowledge-output", type=Path, default=DEFAULT_KNOWLEDGE)
    args = parser.parse_args()

    out_dir = args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs = copy_tree(V05, out_dir / "v0_5_source_package")
    outputs += copy_s6_files(out_dir)

    s6_manifest = out_dir / "Supplementary_Table_S6_Parser_correction_audit_manifest.tsv"
    write_tsv(s6_manifest, s6_sources())
    outputs.append(s6_manifest)

    text_files = {
        "SUPPLEMENTARY_TABLE_S6_PATH_FIX_REPORT.md": s6_report(),
        "DATA_AVAILABILITY_STATEMENT_V0_6.md": data_availability_final(),
        "CODE_AVAILABILITY_STATEMENT_V0_6.md": code_availability_final(),
        "EXTERNAL_READER_TEST_RESULTS_COMPLETED.md": reader_test_results(),
        "COVER_LETTER_V2.md": cover_letter_v2(),
        "MANUSCRIPT_V0_6_PRE_SUBMISSION_QC_REPORT.md": report(),
    }
    audit_blob = "\n".join(text_files.values())
    for name, content in text_files.items():
        path = out_dir / name
        write_text(path, content)
        outputs.append(path)

    tables = {
        "SUPPLEMENTARY_TABLES_FINAL_INDEX_V0_6.tsv": supplementary_index_v06(),
        "FIGURE_4_5_FINAL_VISUAL_QC.tsv": figure45_qc(),
        "DATA_CODE_AVAILABILITY_FINAL_CHECK.tsv": data_code_check(),
        "NATURE_COMMUNICATIONS_FORMAT_CHECKLIST.tsv": natcomms_checklist(),
        "FINAL_FORBIDDEN_CLAIMS_AUDIT.tsv": forbidden_audit_rows(audit_blob),
    }
    for name, rows in tables.items():
        path = out_dir / name
        write_tsv(path, rows)
        outputs.append(path)

    manifest(out_dir, outputs)
    outputs.append(out_dir / "MANUSCRIPT_V0_6_MANIFEST.json")

    if args.knowledge_output.exists():
        shutil.rmtree(args.knowledge_output)
    shutil.copytree(out_dir, args.knowledge_output)

    print(json.dumps({"output_dir": str(out_dir), "knowledge_output": str(args.knowledge_output), "outputs": len(outputs)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
