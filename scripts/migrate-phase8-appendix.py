"""
Phase 8 — appendix migration verification (read-only legacy).

Does not copy files. Confirms learner-download policy and lists archival
reference paths documented in PHASE-8-APPENDIX-REVIEW.md.

Usage:
  python scripts/migrate-phase8-appendix.py
"""
from __future__ import annotations

import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args
from content_sync.migration_paths import class_notes_root, set_migration_source_root

PROJECT = Path(__file__).resolve().parent.parent
DOWNLOADS = PROJECT / "public" / "downloads"

TRANSCRIPT_GLOBS = [
    "*Transcript*.md",
    "*Transcription*.md",
    "*Corrected Transcript*.md",
]


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    add_source_root_argument(parser)
    args = parser.parse_args()
    apply_source_root_from_args(args)
    qc_root = class_notes_root()

    if DOWNLOADS.is_dir():
        pdfs = list(DOWNLOADS.rglob("*.pdf"))
        txts = list(DOWNLOADS.rglob("*.txt"))
        if pdfs or txts:
            print(f"FAIL: learner downloads still present under {DOWNLOADS}")
            print(f"  pdf: {len(pdfs)}, txt: {len(txts)}")
            return 1
    else:
        print("OK: no public/downloads/ directory")

    found: list[Path] = []
    for pattern in TRANSCRIPT_GLOBS:
        found.extend(qc_root.rglob(pattern))
    found = sorted(set(found))
    print(f"Legacy transcript/transcription files under QC notes: {len(found)}")
    for p in found:
        print(f"  {p.relative_to(qc_root)}")

    study = list(qc_root.rglob("Study_Notes.html"))
    print(f"Study_Notes.html monoliths (not migrated): {len(study)}")

    txt_count = len(list(qc_root.rglob("source-material/*.txt")))
    pdf_count = len(list(qc_root.rglob("*.pdf")))
    print(f"Legacy source-material txt: {txt_count}, pdf (anywhere under QC): {pdf_count}")
    print("Phase 8 policy: none of the above are published as site downloads.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())