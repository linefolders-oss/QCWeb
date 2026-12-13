#!/usr/bin/env python3
"""Classify Obsidian references in the website repository."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATTERN = re.compile(r"Obsidian|MyLearningNotes", re.I)

CLASSIFY = {
    ".py": "synchronization_or_legacy_migration",
    ".md": "documentation",
    ".mdx": "published_educational_content",
    ".ts": "application_code",
    ".astro": "application_code",
}


def main() -> int:
    hits = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if any(x in p.parts for x in ("node_modules", ".git", "dist", ".astro")):
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if not PATTERN.search(text):
            continue
        rel = p.relative_to(ROOT).as_posix()
        kind = CLASSIFY.get(p.suffix.lower(), "other")
        if "test" in rel:
            kind = "test_dependency"
        if rel.startswith("docs/CONTENT") and "Phase" in text[:200]:
            kind = "historical_documentation"
        hits.append({"path": rel, "classification": kind})
    active = [
        h
        for h in hits
        if h["classification"]
        in ("synchronization_or_legacy_migration", "application_code")
        and "write_guard" not in h["path"]
    ]
    out = {
        "repository": str(ROOT),
        "match_count": len(hits),
        "active_workflow_dependencies": active,
        "matches": hits,
    }
    dest = Path("docs/audit/obsidian-reference-audit.json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {dest} ({len(hits)} matches, {len(active)} active-classified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())