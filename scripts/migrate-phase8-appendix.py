"""
Phase 8 — appendix migration verification (read-only legacy).

Does not copy files. Confirms learner-download policy and lists archival
reference paths documented in PHASE-8-APPENDIX-REVIEW.md.

Usage:
  python scripts/migrate-phase8-appendix.py
"""
from __future__ import annotations

from pathlib import Path

LEGACY_QC = Path(
    r"C:\Personal\QuantumMechanics\Obsidian\MyLearningNotes"
    r"\02-Quantum-Mechanics-Class-Notes"
)
PROJECT = Path(__file__).resolve().parent.parent
DOWNLOADS = PROJECT / "public" / "downloads"

TRANSCRIPT_GLOBS = [
    "*Transcript*.md",
    "*Transcription*.md",
    "*Corrected Transcript*.md",
]


def main() -> int:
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
        found.extend(LEGACY_QC.rglob(pattern))
    found = sorted(set(found))
    print(f"Legacy transcript/transcription files under QC notes: {len(found)}")
    for p in found:
        print(f"  {p.relative_to(LEGACY_QC)}")

    study = list(LEGACY_QC.rglob("Study_Notes.html"))
    print(f"Study_Notes.html monoliths (not migrated): {len(study)}")

    txt_count = len(list(LEGACY_QC.rglob("source-material/*.txt")))
    pdf_count = len(list(LEGACY_QC.rglob("*.pdf")))
    print(f"Legacy source-material txt: {txt_count}, pdf (anywhere under QC): {pdf_count}")
    print("Phase 8 policy: none of the above are published as site downloads.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())