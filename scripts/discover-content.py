#!/usr/bin/env python3
"""Read-only content discovery from Linefolders."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args  # noqa: E402
from content_sync.config import get_source_config  # noqa: E402
from content_sync.discovery import run_discovery  # noqa: E402
from content_sync.discovery_manifest import DiscoveryEntryStatus  # noqa: E402
from content_sync.migration_paths import set_migration_source_root  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Discover educational content in Linefolders.")
    add_source_root_argument(parser)
    parser.add_argument("--all", action="store_true", help="Discover all areas (default).")
    parser.add_argument("--module", type=int, help="Limit to one ClassNotes module.")
    parser.add_argument("--chapter", type=int, help="Limit to one Essence chapter.")
    parser.add_argument("--new-only", action="store_true", help="Show only new lesson candidates.")
    parser.add_argument("--conflicts-only", action="store_true", help="Show only conflicts/ambiguous entries.")
    parser.add_argument("--json", action="store_true", help="Machine-readable JSON on stdout.")
    parser.add_argument(
        "--output",
        type=str,
        help="Optional path to write discovery manifest JSON (does not write otherwise).",
    )
    args = parser.parse_args()
    apply_source_root_from_args(args)
    set_migration_source_root(args.source_root)

    config = get_source_config(args.source_root)
    if not config.source.exists():
        print(f"Source root not found: {config.source.root}", file=sys.stderr)
        return 1

    manifest = run_discovery(
        config,
        module_filter=args.module,
        chapter_filter=args.chapter,
        new_only=args.new_only,
    )

    if args.output:
        out_path = Path(args.output)
        if ".." in out_path.parts:
            print("Invalid output path", file=sys.stderr)
            return 2
        out_path.write_text(
            json.dumps(manifest.to_dict(), indent=2),
            encoding="utf-8",
        )

    entries = manifest.entries
    if args.new_only:
        entries = [e for e in entries if e.discovery_status == DiscoveryEntryStatus.NEW_CANDIDATE]
    if args.conflicts_only:
        entries = [
            e
            for e in entries
            if e.conflicts or e.discovery_status == DiscoveryEntryStatus.AMBIGUOUS
        ]

    if args.json and not args.output:
        payload = manifest.to_dict()
        if args.new_only or args.conflicts_only:
            payload["entries"] = [e.to_dict() for e in entries]
        print(json.dumps(payload, indent=2))
        code = 0
        if manifest.summary.slug_conflicts or manifest.global_conflicts:
            code = 3
        return code

    s = manifest.summary
    print("=" * 60)
    print("QUANTUM MECHANICS CONTENT DISCOVERY")
    print("=" * 60)
    print()
    print(f"Source: {config.source.root}")
    print()
    print(f"Modules discovered              : {s.modules_discovered}")
    print(f"Publishable modules             : {s.publishable_modules}")
    print(f"Source-material-only modules    : {s.source_material_only_modules}")
    print(f"Empty modules                   : {s.empty_modules}")
    print(f"Ambiguous modules               : {s.ambiguous_modules}")
    print(f"Essence chapters                : {s.essence_chapters}")
    print()
    print(f"Existing mapped lessons         : {s.existing_mapped_lessons}")
    print(f"New lesson candidates           : {s.new_lesson_candidates}")
    print(f"Website-primary lessons         : {s.website_primary_lessons}")
    print(f"Incomplete source mappings      : {s.incomplete_source_mappings}")
    print(f"Excluded Markdown files         : {s.excluded_markdown_files}")
    print(f"Ambiguous candidates            : {s.ambiguous_candidates}")
    print(f"Slug conflicts                  : {s.slug_conflicts}")
    print()

    for mod in manifest.modules:
        if args.module is not None and mod.module_number != args.module:
            continue
        print(f"Module {mod.module_number:02d}:")
        print(f"  Title  : {mod.title}")
        print(f"  Status : {mod.status.value.upper()}")
        if mod.warnings:
            for w in mod.warnings:
                print(f"  Warning: {w}")
        print()

    if args.new_only or args.conflicts_only:
        print("Filtered entries:")
        for e in entries[:50]:
            print(f"  {e.discovery_status.value}: {e.source_markdown or e.slug}")
            for c in e.conflicts:
                print(f"    conflict: {c}")
        if len(entries) > 50:
            print(f"  ... and {len(entries) - 50} more")

    print("=" * 60)

    if manifest.global_conflicts:
        return 3
    if s.slug_conflicts:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())