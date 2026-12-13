#!/usr/bin/env python3
"""Revalidate low-risk adopt_source candidates against current production (read-only)."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.asset_sync import build_asset_manifest
from content_sync.asset_manifest import AssetComparisonStatus
from content_sync.config import get_source_config
from content_sync.mapping import load_content_map
from content_sync.migration_preview import (
    _convert_entry_body,
    _normalize_for_compare,
    _split_mdx,
    run_preview,
)
from content_sync.sync_state import load_sync_state

_AUDIT = _ROOT / "docs" / "audit"
_PROPOSED = _AUDIT / "proposed-lesson-resolutions.json"
PILOT_DONE = "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations"


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    proposed = json.loads(_PROPOSED.read_text(encoding="utf-8"))
    adopt_ids = [
        r["lesson_id"]
        for r in proposed["resolutions"]
        if r.get("proposed_decision") == "adopt_source"
    ]
    remaining = [s for s in adopt_ids if s != PILOT_DONE]

    config = get_source_config()
    cm = load_content_map()
    preview = run_preview(source_root=config.source.root, all_entries=True)
    preview_by = {r.slug: r for r in preview.results}
    state = load_sync_state()
    manifest = build_asset_manifest(config, project_root=_ROOT, all_entries=True)

    results: list[dict] = []
    excluded: list[dict] = []

    for slug in remaining:
        entry = next((e for e in cm.trackable_lesson_entries() if e.slug == slug), None)
        prev = preview_by.get(slug)
        row: dict = {
            "lesson_id": slug,
            "title": entry.raw.get("title") if entry else None,
            "eligible": False,
            "issues": [],
        }
        if not entry:
            row["issues"].append("missing_content_map_entry")
            excluded.append(row)
            continue

        src = entry.source_markdown_path(config)
        dest = entry.destination_mdx_path(_ROOT)
        row["source_path"] = str(src) if src else None
        row["destination_mdx"] = entry.raw.get("destination_mdx")
        row["destination_assets"] = entry.raw.get("destination_assets")
        row["source_sha256"] = sha256_file(src) if src else None
        row["destination_sha256"] = sha256_file(dest) if dest else None
        row["diff_reason"] = prev.classification.value if prev else "missing_preview"
        row["state_classification"] = (
            state.lessons[slug].classification if state and slug in state.lessons else None
        )

        if not src or not src.is_file():
            row["issues"].append("missing_source_markdown")
        if not dest.is_file():
            row["issues"].append("missing_destination_mdx")

        if prev and prev.classification.value not in (
            "frontmatter_only",
            "frontmatter_and_imports",
        ):
            row["issues"].append(f"unexpected_diff_reason:{prev.classification.value}")

        body_match = False
        if src and src.is_file() and dest.is_file():
            try:
                body, missing = _convert_entry_body(entry, src, config)
                row["missing_asset_refs_in_md"] = missing
                _, web_body = _split_mdx(dest.read_text(encoding="utf-8"))
                gen_n = _normalize_for_compare(body)
                web_n = _normalize_for_compare(web_body)
                body_match = gen_n == web_n
                row["educational_body_matches_published"] = body_match
                if not body_match:
                    row["issues"].append("body_difference")
            except Exception as exc:
                row["issues"].append(f"conversion_error:{exc}")

        if dest.is_file():
            mdx = dest.read_text(encoding="utf-8")
            fm, body = _split_mdx(mdx)
            row["has_starlight_frontmatter"] = bool(fm.strip())
            row["imports_lesson_embed"] = bool(re.search(r"import\s+LessonEmbed", mdx))
            row["lesson_embed_usages"] = len(re.findall(r"<LessonEmbed\b", mdx))
            row["custom_components"] = sorted(
                set(re.findall(r"<([A-Z][A-Za-z0-9]+)", body))
                - {"LessonEmbed"}
            )

        asset_rows = [
            e
            for e in manifest.entries
            if slug in (e.owner_lesson_id, *e.associated_lesson_ids)
        ]
        row["asset_count"] = len(asset_rows)
        row["assets_identical"] = sum(
            1 for e in asset_rows if e.comparison_status == AssetComparisonStatus.IDENTICAL
        )
        row["assets_prepared_drift"] = sum(
            1
            for e in asset_rows
            if e.comparison_status
            not in (AssetComparisonStatus.IDENTICAL, AssetComparisonStatus.NEW_ASSET)
        )
        row["asset_entries"] = [
            {
                "destination": e.destination,
                "asset_type": e.asset_type.value,
                "comparison_status": e.comparison_status.value,
                "source_sha256": e.source_sha256,
                "prepared_sha256": e.prepared_sha256,
                "destination_sha256": e.destination_sha256,
            }
            for e in asset_rows
        ]

        if row["state_classification"] == "source_managed":
            row["issues"].append("already_source_managed")

        row["eligible"] = (
            not row["issues"]
            and body_match
            and row.get("educational_body_matches_published") is True
        )
        if row["eligible"]:
            results.append(row)
        else:
            excluded.append(row)

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "pilot_completed_lesson": PILOT_DONE,
        "remaining_candidate_count": len(remaining),
        "eligible_count": len(results),
        "excluded_count": len(excluded),
        "eligible": results,
        "excluded": excluded,
    }
    out_path = _AUDIT / "adoption-candidate-validation.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}")
    print(f"eligible={len(results)} excluded={len(excluded)}")
    return 0 if len(results) == len(remaining) else 1


if __name__ == "__main__":
    raise SystemExit(main())