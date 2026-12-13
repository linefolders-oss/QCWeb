#!/usr/bin/env python3
"""Read-only asset synchronization preview."""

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
from content_sync.asset_preview import run_asset_preview  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Preview Linefolders asset synchronization.")
    add_source_root_argument(parser)
    parser.add_argument("--all", action="store_true", help="All mapped trackable lessons.")
    parser.add_argument("--module", type=int, help="ClassNotes module number.")
    parser.add_argument("--chapter", type=int, help="Essence chapter number.")
    parser.add_argument("--include-new", action="store_true", help="Include new lesson candidates.")
    parser.add_argument("--conflicts-only", action="store_true", help="Show only conflicts.")
    parser.add_argument("--json", action="store_true", help="Machine-readable JSON.")
    parser.add_argument(
        "--stage-output",
        type=str,
        help="Copy prepared assets into this staging directory (not production).",
    )
    parser.add_argument(
        "--no-stage",
        action="store_true",
        help="Skip copying to a temporary staging directory (plan-only).",
    )
    args = parser.parse_args()
    apply_source_root_from_args(args)

    report = run_asset_preview(
        source_root=args.source_root,
        module=args.module,
        chapter=args.chapter,
        all_entries=args.all,
        include_new=args.include_new,
        stage_output=args.stage_output,
        stage_in_memory=not args.no_stage,
    )
    manifest = report.manifest
    s = manifest.summary

    if args.json:
        payload = manifest.to_dict()
        payload["publication_ready"] = report.publication_ready
        payload["staging_path"] = report.staging_path
        payload["staged_files"] = report.staged_files
        if report.validation:
            payload["reference_validation"] = {
                "valid": report.validation.valid_count,
                "invalid": report.validation.invalid_count,
            }
        if args.conflicts_only:
            payload["entries"] = [
                e.to_dict()
                for e in manifest.entries
                if e.conflicts or e.comparison_status.value == "conflict"
            ]
        print(json.dumps(payload, indent=2))
        return report.exit_code

    config = get_source_config(args.source_root)
    print("=" * 60)
    print("QUANTUM MECHANICS ASSET SYNCHRONIZATION PREVIEW")
    print("=" * 60)
    print()
    print(f"Source: {config.source.root}")
    print("Mode  : Preview only")
    print()
    print(f"Lessons inspected          : {s.lessons_inspected}")
    print(f"Asset directories          : {s.asset_directories}")
    print(f"HTML demonstrations        : {s.html_demonstrations}")
    print(f"Images                     : {s.images}")
    print(f"JavaScript files           : {s.javascript_files}")
    print(f"CSS files                  : {s.css_files}")
    print(f"Other supported assets     : {s.other_supported}")
    print()
    print(f"Identical assets           : {s.identical_assets}")
    print(f"New assets                 : {s.new_assets}")
    print(f"Different prepared assets  : {s.prepared_differences}")
    print(f"Shared assets              : {s.shared_assets}")
    print(f"Website-managed assets     : {s.website_managed}")
    print(f"Missing dependencies       : {s.missing_dependencies}")
    print(f"Destination conflicts      : {s.destination_conflicts}")
    print()
    print(f"HTML embed references      : {s.html_embed_references}")
    print(f"Valid references           : {s.valid_references}")
    print(f"Invalid references         : {s.invalid_references}")
    print()
    print(f"Production files modified  : {s.production_files_modified}")
    if report.staging_path:
        print(f"Staged files               : {report.staged_files} → {report.staging_path}")
    print()

    entries = manifest.entries
    if args.conflicts_only:
        entries = [e for e in entries if e.conflicts]
    for e in entries[:80]:
        if args.conflicts_only and not e.conflicts:
            continue
        line = f"{e.source} → public/{e.destination} [{e.comparison_status.value}]"
        if e.conflicts:
            line += f" CONFLICT: {e.conflicts}"
        print(line)
    if len(entries) > 80 and not args.conflicts_only:
        print(f"... and {len(entries) - 80} more entries")

    if manifest.embed_audit:
        print()
        print("Global embed audit:")
        for a in manifest.embed_audit:
            print(f"  {a.filename}: {a.comparison_status.value} — {a.notes or 'ok'}")

    if report.map_issues:
        print()
        print("Map issues:")
        for issue in report.map_issues:
            print(f"  - {issue}")

    print("=" * 60)
    return report.exit_code


if __name__ == "__main__":
    raise SystemExit(main())