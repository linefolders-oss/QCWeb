"""
Remove learner-facing PDF/TXT download links and related prose from site content.
Used during migration (sanitize) and: python scripts/strip_learner_pdf_txt.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
CONTENT = PROJECT / "src" / "content"

# Remove entire "## Source material" sections (through next ## or EOF)
_SOURCE_MATERIAL_SECTION = re.compile(
    r"\n## Source material(?:\s*\([^)]+\))?\s*\n(?:.*?\n)*?(?=\n## |\Z)",
    re.DOTALL,
)

# List items linking to /downloads/...pdf or .txt
_DOWNLOAD_LIST_ITEM = re.compile(
    r"^- \[[^\]]*\]\(/downloads/[^\)]+\.(?:pdf|txt)\)\s*\n",
    re.MULTILINE | re.IGNORECASE,
)

# Inline markdown links to downloads
_DOWNLOAD_LINK = re.compile(
    r"\[([^\]]*)\]\(/downloads/[^\)]+\.(?:pdf|txt)(?:\?[^\)]*)?\)",
    re.IGNORECASE,
)

# Google docs viewer (legacy)
_GDOCS_VIEWER = re.compile(
    r"https?://docs\.google\.com/viewer\?[^\s\)\]\"']+",
    re.IGNORECASE,
)

_REPLACEMENTS: list[tuple[str, str]] = [
    (
        r"3\. Use the \[PDF slides\]\([^\)]+\) and \[bootcamp transcript\]\([^\)]+\) alongside the lecture\.",
        "3. Work through the [interactive lecture](/quantum-mechanics/module-01-pre-course/linear-algebra-lecture-with-visualizations.html) and the written topic pages on this site.",
    ),
    (
        r"and \[source downloads\]\(/downloads/quantum-mechanics/module-01/\)",
        "and the [module overview](/quantum-mechanics/module-01-pre-course/)",
    ),
    (
        r"\*\*Sources:\*\* `01 QC Foundations Part A\.pdf` \(slides\) and `QC_Foundations_Part_A_Corrected_Transcription\.md` \(edited transcript\)",
        "**Sources:** IIT Delhi QC Foundations Part A lecture (content consolidated in this lesson and the interactive demonstrations on this page)",
    ),
    (
        r"\*\*Source:\*\* `01 Core Algorithms \(Part F\)\.txt` \(lecture transcript\) and `01 Core Algorithms \(Part F\)\.pdf` \(60 PDF pages, including annotated and progressively revealed versions of slides 1–19 of a 29-slide deck\)\.",
        "**Source:** IIT Delhi *Core Algorithms Part F* lecture (spoken lecture and slides consolidated in these notes).",
    ),
    (
        r"This is a self-study companion to `02 Core Algorithms Wrap-up \(Part B\)\.txt` and the annotated PDF of the same name \(86 PDF pages; printed slides 21–51, with incremental reveals and handwritten exercise pages\)\. ",
        "This is a self-study companion to the *Core Algorithms Wrap-up Part B* lecture (slides 21–51, with incremental reveals and handwritten exercise pages). ",
    ),
    (
        r"Based on Prof\. Amit Kumar's Quantum Algorithms 4 lecture \(IIT Delhi\): `03 Core Algorithms Wrap-up Part A\.txt` and the 89-page annotated PDF of the same name\. Page references below mean physical PDF pages, not the repeated slide numbers\. The transcript determines the teaching order;",
        "Based on Prof. Amit Kumar's Quantum Algorithms 4 lecture (IIT Delhi). Page references below mean physical slide-deck pages, not the repeated slide numbers. The spoken lecture determines the teaching order;",
    ),
    (
        r"This document is grounded in the complete \*\*`01 Gates & Circuit Design \(Part C\)\.txt`\*\* and \*\*`01 Gates & Circuit Design \(Part C\)\.pdf`\*\*\. Its section order follows the spoken lecture more closely than the PDF's compact slide order,",
        "This document follows the complete *Gates & Circuit Design Part C* lecture. Its section order follows the spoken lecture more closely than the compact slide order,",
    ),
    (
        r"\*\*Source files:\*\* `03 Gates & Circuit Design \(Part E\)\.txt` \(complete lecture transcript\), `03 Gates & Circuit Design \(Part E\)\.pdf` \(12 pages, 14 numbered slides, progressive builds\), and `Pasted text\(7\)\.txt` \(study-package instructions\)\. ",
        "**Scope:** ",
    ),
    (
        r"\*\*Sources:\*\* \*01 Gates Circuit Design Part D\.txt\* \(lecture transcript\) and \*01 Gates Circuit Design Part D\.pdf\* \(26 numbered slides, presented with repeated build frames across 17 PDF pages\)\.",
        "**Sources:** IIT Delhi *Gates Circuit Design Part D* lecture (26 numbered slides, presented with repeated build frames across 17 deck pages).",
    ),
    (
        r"\*\*Source guide:\*\* the supplied transcript is the teaching sequence; the 63-page PDF contains progressive builds of slides 13–33 of \*Quantum Algorithms 3\* and handwritten working\. Page references below are PDF page numbers, not the printed slide numbers\.",
        "**Source guide:** The spoken lecture is the teaching sequence; the slide deck contains progressive builds of slides 13–33 of *Quantum Algorithms 3* and handwritten working. Page references below are slide-deck page numbers, not the printed slide numbers.",
    ),
]


def strip_learner_pdf_txt_references(text: str) -> str:
    text = _SOURCE_MATERIAL_SECTION.sub("\n", text)
    text = _DOWNLOAD_LIST_ITEM.sub("", text)
    text = _GDOCS_VIEWER.sub("", text)

    def _drop_download_link(m: re.Match[str]) -> str:
        label = m.group(1).strip().lower()
        if "pdf" in label or "transcript" in label or "text)" in label or label.endswith(".txt") or label.endswith(".pdf"):
            return ""
        return m.group(0)

    text = _DOWNLOAD_LINK.sub(_drop_download_link, text)

    for pattern, repl in _REPLACEMENTS:
        text = re.sub(pattern, repl, text)

    text = re.sub(
        r"^3\. Use the \[PDF slides\]\(/downloads/[^\n]+\) and\s+alongside the lecture\.\s*\n",
        "",
        text,
        flags=re.MULTILINE,
    )

    # Study step lines that only pointed at downloads
    text = re.sub(
        r"^- \[[^\]]*(?:PDF|transcript|\.pdf|\.txt)[^\]]*\]\(/downloads/[^\)]+\)\s*\n",
        "",
        text,
        flags=re.MULTILINE | re.IGNORECASE,
    )

    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text


def clean_content_tree(root: Path = CONTENT) -> list[Path]:
    changed: list[Path] = []
    for path in sorted(root.rglob("*")):
        if path.suffix.lower() not in {".mdx", ".md"}:
            continue
        original = path.read_text(encoding="utf-8")
        updated = strip_learner_pdf_txt_references(original)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed.append(path)
    return changed


def main() -> int:
    changed = clean_content_tree()
    for p in changed:
        print(f"updated: {p.relative_to(PROJECT)}")
    print(f"OK: {len(changed)} content file(s) updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())