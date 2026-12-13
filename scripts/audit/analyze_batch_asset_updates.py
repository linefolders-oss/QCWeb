#!/usr/bin/env python3
"""Analyze non-identical assets for remaining-14 batch adoption candidates."""

from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.assets import prepare_html_content
from content_sync.config import get_source_config
from content_sync.mapping import load_content_map

ADOPTED = {
    "basic-mathematics/essence-linear-algebra/03-linear-transformations-and-matrices",
    "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations",
}
OUT = _ROOT / "docs" / "audit" / "remaining-14-asset-analysis.json"


def classify_html_diff(lf_text: str, pub_text: str) -> dict:
    sm = difflib.SequenceMatcher(None, lf_text, pub_text)
    ratio = sm.ratio()
    reasons: list[str] = []
    if lf_text == pub_text:
        reasons.append("none")
        return {"ratio": 1.0, "reasons": reasons, "educational_risk": False}

    if "lecture-notes.md" in lf_text and "notes.md" in pub_text and "lecture-notes.md" not in pub_text:
        if re.search(r'href="\.\./notes/notes\.md"', pub_text) and re.search(
            r'href="\.\./notes/lecture-notes\.md"', lf_text
        ):
            reasons.append("navigation_link_notes_md_vs_lecture_notes_md")

    if "/embed/qm-embed-child.js" in pub_text and "/embed/qm-embed-child.js" not in lf_text:
        reasons.append("embed_script_already_on_production")
    elif "/embed/qm-embed-child.js" in lf_text and lf_text != pub_text:
        reasons.append("embed_path_normalization_on_copy")

    if lf_text.replace("\r\n", "\n") == pub_text.replace("\r\n", "\n"):
        reasons.append("line_ending_only_raw_bytes")

    opcodes = [op for op in sm.get_opcodes() if op[0] != "equal"]
    if len(opcodes) == 1 and opcodes[0][0] in ("replace", "delete", "insert"):
        a, b, c, d = opcodes[0][1], opcodes[0][2], opcodes[0][3], opcodes[0][4]
        frag_lf, frag_pub = lf_text[a:b], pub_text[c:d]
        if "lecture-" in frag_lf or "lecture-" in frag_pub:
            if not reasons:
                reasons.append("minor_text_fragment")

    educational_risk = ratio < 0.99 and "navigation_link" not in str(reasons)
    if not reasons:
        reasons.append("unclassified_review_required")
        educational_risk = ratio < 0.995

    return {
        "ratio": round(ratio, 6),
        "reasons": reasons,
        "educational_risk": educational_risk,
        "diff_opcode_count": len(opcodes),
    }


def main() -> int:
    validation = json.loads(
        (_ROOT / "docs/audit/adoption-candidate-validation.json").read_text(encoding="utf-8")
    )
    cfg = get_source_config()
    cm = load_content_map()
    by_slug = {e.slug: e for e in cm.trackable_lesson_entries()}

    report: dict = {"lessons": [], "blocking_educational_risk": []}

    for row in validation.get("eligible", []):
        slug = row["lesson_id"]
        if slug in ADOPTED:
            continue
        entry = by_slug[slug]
        src_path = row.get("source_path")
        chapter_root = Path(src_path).parent.parent if src_path else None
        lesson_out = {
            "lesson_id": slug,
            "title": entry.raw.get("title"),
            "html_updates": [],
            "html_skips": 0,
            "image_skips": 0,
            "image_creates": 0,
        }
        for ae in row.get("asset_entries", []):
            status = ae.get("comparison_status")
            dest = ae["destination"]
            atype = ae.get("asset_type")
            if status == "identical":
                if atype == "html":
                    lesson_out["html_skips"] += 1
                elif atype == "image":
                    lesson_out["image_skips"] += 1
                continue
            if status == "new_asset" and atype == "html":
                src_md = entry.source_markdown_path(cfg)
                lf_anim = (
                    src_md.parent.parent / "animations" / Path(dest).name
                    if src_md
                    else Path()
                )
                lesson_out.setdefault("html_creates", []).append(
                    {
                        "destination": dest,
                        "planned_operation": "create",
                        "reason": "missing_destination_file_on_production",
                        "source_exists": lf_anim.is_file(),
                    }
                )
                continue
            if atype != "html" or status != "prepared_difference":
                lesson_out.setdefault("other_asset_ops", []).append(
                    {"destination": dest, "status": status, "asset_type": atype}
                )
                continue
            name = Path(dest).name
            lf_anim = (chapter_root / "animations" / name) if chapter_root else Path()
            if not lf_anim.is_file():
                src_md = entry.source_markdown_path(cfg)
                if src_md and src_md.is_file():
                    lf_anim = src_md.parent.parent / "animations" / name
            pub = _ROOT / "public" / dest
            lf_p = prepare_html_content(lf_anim.read_text(encoding="utf-8"))
            pub_p = prepare_html_content(pub.read_text(encoding="utf-8"))
            analysis = classify_html_diff(lf_p, pub_p)
            item = {
                "destination": dest,
                "planned_operation": "update",
                "prepared_sha256": ae.get("prepared_sha256"),
                "destination_sha256": ae.get("destination_sha256"),
                **analysis,
            }
            lesson_out["html_updates"].append(item)
            if analysis["educational_risk"]:
                report["blocking_educational_risk"].append(slug + ":" + dest)

        report["lessons"].append(lesson_out)

    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"lessons={len(report['lessons'])} blocking={len(report['blocking_educational_risk'])}")
    return 2 if report["blocking_educational_risk"] else 0


if __name__ == "__main__":
    raise SystemExit(main())