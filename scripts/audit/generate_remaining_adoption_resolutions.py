#!/usr/bin/env python3
"""Emit fresh dual-hash adopt_source resolutions for validated remaining candidates."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

_AUDIT_ROOT = Path(__file__).resolve().parents[2] / "docs" / "audit"
_VALIDATION = _AUDIT_ROOT / "adoption-candidate-validation.json"
_OUT = _AUDIT_ROOT / "proposed-remaining-adoption-resolutions.json"
PILOT_DONE = "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations"


def main() -> int:
    if not _VALIDATION.is_file():
        print(f"Missing {_VALIDATION}; run validate_remaining_adoptions.py first", file=sys.stderr)
        return 1
    data = json.loads(_VALIDATION.read_text(encoding="utf-8"))
    eligible = data.get("eligible") or []
    if not eligible:
        print("No eligible candidates in validation file", file=sys.stderr)
        return 1

    resolutions = []
    for row in sorted(eligible, key=lambda r: r["lesson_id"]):
        lesson_id = row["lesson_id"]
        if lesson_id == PILOT_DONE:
            continue
        asset_entries = row.get("asset_entries") or []
        html_drift = [e for e in asset_entries if e.get("comparison_status") == "prepared_difference"]
        expected_asset_writes = len(html_drift)
        resolutions.append(
            {
                "lesson_id": lesson_id,
                "title": row.get("title"),
                "decision": "adopt_source",
                "proposed_not_active": True,
                "classification": row.get("diff_reason"),
                "source_path": row.get("source_path"),
                "destination_mdx": row.get("destination_mdx"),
                "destination_assets": row.get("destination_assets"),
                "source_sha256": row["source_sha256"],
                "destination_sha256": row["destination_sha256"],
                "educational_body_matches_published": row.get("educational_body_matches_published"),
                "lesson_embed_usages": row.get("lesson_embed_usages", 0),
                "asset_verification": {
                    "asset_count": row.get("asset_count", 0),
                    "assets_identical": row.get("assets_identical", 0),
                    "assets_prepared_drift": row.get("assets_prepared_drift", 0),
                    "prepared_difference_destinations": [e["destination"] for e in html_drift],
                },
                "expected_sync_operations": {
                    "initial_op": "UPDATE",
                    "initial_reason": "initial_adopt_source",
                    "expected_mdx_body_sync": True,
                    "expected_frontmatter_preserved": True,
                    "expected_asset_file_writes": expected_asset_writes,
                    "post_adopt_classification": "source_managed",
                },
                "notes": (
                    "Hash-bound adopt_source; preserve website frontmatter/imports/LessonEmbed. "
                    f"Prepared HTML drift: {row.get('assets_prepared_drift', 0)} file(s) align on first apply."
                ),
            }
        )

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "proposed_not_active": True,
        "pilot_already_source_managed": PILOT_DONE,
        "resolution_count": len(resolutions),
        "resolutions": resolutions,
    }
    _OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {_OUT} ({len(resolutions)} resolutions)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())