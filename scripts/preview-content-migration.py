#!/usr/bin/env python3
"""Read-only migration preview (Linefolders → MDX comparison)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args  # noqa: E402
from content_sync.config import get_source_config  # noqa: E402
from content_sync.migration_preview import DiffClass, PreviewReportWithAssets, run_preview  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Preview Linefolders migration vs published MDX.")
    add_source_root_argument(parser)
    parser.add_argument("--chapter", type=int, help="Essence chapter number (1–16).")
    parser.add_argument("--module", type=int, help="ClassNotes module number.")
    parser.add_argument("--all", action="store_true", help="Preview all mapped trackable lessons.")
    parser.add_argument(
        "--include-new",
        action="store_true",
        help="Also preview newly discovered lesson candidates (not on website).",
    )
    parser.add_argument(
        "--include-assets",
        action="store_true",
        help="Run asset plan, staging preview, and reference validation.",
    )
    parser.add_argument(
        "--keep-temp",
        action="store_true",
        help="Reserved for future use; preview does not write MDX.",
    )
    args = parser.parse_args()
    apply_source_root_from_args(args)

    preview_result = run_preview(
        source_root=args.source_root,
        chapter=args.chapter,
        module=args.module,
        all_entries=args.all,
        include_new=args.include_new,
        include_assets=args.include_assets,
    )
    asset_report = None
    if isinstance(preview_result, PreviewReportWithAssets):
        report = preview_result.preview
        asset_report = preview_result.asset_report
    else:
        report = preview_result

    config = get_source_config(args.source_root)
    print("=" * 60)
    print("CONTENT MIGRATION PREVIEW")
    print("=" * 60)
    print(f"Source root: {config.source.root}")
    print(f"Entries previewed: {len(report.results)}")
    print()

    counts: dict[str, int] = {}
    for r in report.results:
        counts[r.classification.value] = counts.get(r.classification.value, 0) + 1
        line = f"{r.slug}: {r.classification.value}"
        if r.message:
            line += f" — {r.message}"
        if r.missing_assets:
            line += f" [missing assets: {', '.join(r.missing_assets[:5])}]"
        print(line)

    print()
    print("Summary:")
    for key, val in sorted(counts.items()):
        print(f"  {key}: {val}")

    if report.map_issues:
        print()
        print("Map / validation issues:")
        for issue in report.map_issues:
            print(f"  - {issue}")

    if asset_report is not None:
        s = asset_report.manifest.summary
        print()
        print("Asset preview:")
        print(f"  planned assets: {len(asset_report.manifest.entries)}")
        print(f"  identical: {s.identical_assets}  new: {s.new_assets}  diff: {s.prepared_differences}")
        print(f"  embed refs valid: {s.valid_references}  invalid: {s.invalid_references}")
        print(f"  publication_ready: {asset_report.publication_ready}")

    print("=" * 60)
    _ = args.keep_temp
    code = report.exit_code
    if asset_report is not None and asset_report.exit_code > code:
        code = asset_report.exit_code
    return code


if __name__ == "__main__":
    raise SystemExit(main())