#!/usr/bin/env python3
"""Read-only Chapter 03 pre-adoption verification (hashes, HTML, MDX)."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.assets import (
    prepare_html_content,
    prepared_html_bytes,
    semantic_prepared_html_sha256,
)
from content_sync.config import get_source_config
from content_sync.mapping import load_content_map
from content_sync.migration_preview import (
    _convert_entry_body,
    _normalize_for_compare,
    _split_mdx,
)

LESSON_ID = "basic-mathematics/essence-linear-algebra/03-linear-transformations-and-matrices"
LF_REL = Path("BasicMaths/Essence of linear algebra/03-Linear Transformations And Matrices")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    proposed_path = _ROOT / "docs/audit/proposed-remaining-adoption-resolutions.json"
    ch03 = next(
        r
        for r in json.loads(proposed_path.read_text(encoding="utf-8"))["resolutions"]
        if r["lesson_id"] == LESSON_ID
    )
    cfg = get_source_config()
    entry = next(e for e in load_content_map().trackable_lesson_entries() if e.slug == LESSON_ID)
    src = entry.source_markdown_path(cfg)
    dest = entry.destination_mdx_path(_ROOT)
    if not src or not src.is_file() or not dest.is_file():
        print("Missing source or destination")
        return 1

    src_h, dst_h = sha256_file(src), sha256_file(dest)
    print("=== HASH VERIFICATION ===")
    print("lesson_id:", LESSON_ID)
    ok = True
    for label, prop, live in (
        ("source", ch03["source_sha256"], src_h),
        ("destination_mdx", ch03["destination_sha256"], dst_h),
    ):
        match = prop == live
        ok = ok and match
        print(f"{label}: proposed={prop}")
        print(f"{label}: live    ={live} {'OK' if match else 'FAIL'}")

    mdx = dest.read_text(encoding="utf-8")
    fm, body = _split_mdx(mdx)
    body_conv, missing = _convert_entry_body(entry, src, cfg)
    print("\n=== MDX PRESERVATION (publish-time expectations) ===")
    print("has_starlight_frontmatter:", bool(fm.strip()))
    print("imports_lesson_embed:", "import LessonEmbed" in mdx)
    print("lesson_embed_usages:", len(re.findall(r"<LessonEmbed\b", mdx)))
    anim_refs = [
        s
        for s in re.findall(r'src="([^"]+)"', mdx)
        if "03-linear-transformations" in s and "animations" in s
    ]
    print("interactive_animation_refs:", len(anim_refs), anim_refs)
    print("missing_asset_refs_in_md:", missing)
    body_match = _normalize_for_compare(body_conv) == _normalize_for_compare(body)
    print("educational_body_matches:", body_match)
    ok = ok and body_match and not missing

    lf_root = cfg.source.root
    assets_rel = ch03["destination_assets"]
    print("\n=== HTML ASSETS (prepared_difference) ===")
    for rel in ch03["asset_verification"]["prepared_difference_destinations"]:
        name = Path(rel).name
        lf = lf_root / LF_REL / "animations" / name
        pub = _ROOT / "public" / rel
        sem_lf = semantic_prepared_html_sha256(lf)
        sem_pub = semantic_prepared_html_sha256(pub)
        prep_from_lf = hashlib.sha256(prepared_html_bytes(lf)).hexdigest()
        text_lf = prepare_html_content(lf.read_text(encoding="utf-8"))
        text_pub = prepare_html_content(pub.read_text(encoding="utf-8"))
        print(f"\n--- {name} ---")
        print("  status: prepared_difference (expected pre-adopt)")
        print("  semantic_prepared equal:", sem_lf == sem_pub)
        print("  post-copy target hash:", prep_from_lf[:20] + "...")
        print("  prepared_text_equal:", text_lf == text_pub)
        print("  production_embed_script:", "/embed/qm-embed-child.js" in pub.read_text(encoding="utf-8"))
        if sem_lf != sem_pub:
            ok = False
            print("  FAIL: semantic mismatch — review before adopt")

    print("\n=== OVERALL ===", "PASS" if ok else "STOP — issues found")
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())