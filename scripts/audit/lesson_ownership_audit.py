#!/usr/bin/env python3
"""Per-lesson ownership recommendations for all 64 trackable published lessons."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.asset_discovery import sha256_file
from content_sync.config import get_source_config
from content_sync.mapping import load_content_map
from content_sync.migration_preview import DiffClass, run_preview
from content_sync.sync_baseline import CLASS_DIVERGENT_PROTECTED, _classify_entry

_OBSIDIAN_VAULT = Path(r"C:\Personal\QuantumMechanics\Obsidian\MyLearningNotes")

OWNERSHIP_MAP = {
    "equivalent_source_managed": "source_managed",
    "divergent_protected": "source_requires_reconciliation",
    "website_managed": "website_managed",
    "website_primary": "website_managed",
    "empty_source": "incomplete_source_protected",
    "partial_source": "incomplete_source_protected",
    "transcript_reference_only": "transcript_reference_only",
    "missing_source": "source_requires_reconciliation",
    "unverified": "source_managed_after_review",
    "new_candidate": "source_managed_after_review",
}


def find_obsidian_note(entry) -> Path | None:
    if not _OBSIDIAN_VAULT.is_dir():
        return None
    slug = entry.slug
    tail = slug.split("/")[-1]
    for p in _OBSIDIAN_VAULT.rglob("*.md"):
        if p.stem.replace("-", "").lower() == tail.replace("-", "")[:20]:
            return p
    return None


def diff_reason(preview) -> str:
    if preview is None:
        return "no_preview"
    c = preview.classification
    if c == DiffClass.BODY_DIFFERENCE:
        return "body_difference"
    if c == DiffClass.FORMATTING_ONLY:
        return "formatting_only"
    if c == DiffClass.FRONTMATTER_ONLY:
        return "frontmatter_only"
    if c == DiffClass.FRONTMATTER_AND_IMPORTS:
        return "frontmatter_and_imports"
    if c == DiffClass.IDENTICAL:
        return "identical"
    return c.value if hasattr(c, "value") else str(c)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-out", type=Path, default=Path("docs/audit/lesson-ownership.json"))
    parser.add_argument("--summary-out", type=Path, default=Path("docs/audit/lesson-ownership-summary.md"))
    args = parser.parse_args()

    config = get_source_config()
    project = Path(__file__).resolve().parents[2]
    preview = run_preview(source_root=config.source.root, all_entries=True)
    preview_by_slug = {r.slug: r for r in preview.results}
    cm = load_content_map()

    lessons = []
    for entry in cm.trackable_lesson_entries():
        prev = preview_by_slug.get(entry.slug)
        internal = _classify_entry(entry, config, project, prev)
        recommendation = OWNERSHIP_MAP.get(internal, "source_managed_after_review")
        src = entry.source_markdown_path(config)
        dest = entry.destination_mdx_path(project)
        obs = find_obsidian_note(entry)
        lessons.append(
            {
                "lesson_id": entry.slug,
                "internal_classification": internal,
                "ownership_recommendation": recommendation,
                "mapping_status": entry.mapping_status,
                "diff_reason": diff_reason(prev),
                "source_path": str(src) if src else None,
                "source_sha256": sha256_file(src) if src and src.is_file() else None,
                "destination_mdx": entry.raw.get("destination_mdx"),
                "destination_sha256": sha256_file(dest) if dest.is_file() else None,
                "obsidian_candidate": str(obs) if obs else None,
                "resolution_proposal": (
                    "Add hash-bound entry to sync_resolutions.json after human review"
                    if internal == CLASS_DIVERGENT_PROTECTED
                    else None
                ),
            }
        )

    payload = {
        "lesson_count": len(lessons),
        "divergent_count": sum(1 for l in lessons if l["internal_classification"] == CLASS_DIVERGENT_PROTECTED),
        "lessons": lessons,
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    divergent = [l for l in lessons if l["ownership_recommendation"] == "source_requires_reconciliation"]
    summary = [
        "# Lesson ownership recommendations",
        "",
        f"Trackable lessons: **{len(lessons)}**",
        f"Divergent (`source_requires_reconciliation`): **{len(divergent)}**",
        "",
        "See `lesson-ownership.json` for per-lesson hashes and proposed resolutions.",
        "",
        "## Transition (no automatic apply)",
        "",
        "1. Review each `source_requires_reconciliation` lesson in the JSON report.",
        "2. For harmless formatting-only diffs, add a reviewed hash-bound resolution.",
        "3. For educational diffs, reconcile in Linefolders or mark `website_managed`.",
        "4. Run `npm run sync:content -- --init-baseline --dry-run` then authorized `--init-baseline --apply`.",
        "",
    ]
    args.summary_out.write_text("\n".join(summary), encoding="utf-8")
    print(f"Wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())