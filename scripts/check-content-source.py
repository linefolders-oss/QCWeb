#!/usr/bin/env python3
"""
Read-only diagnostic for the Linefolders content source and path resolvers.

Does not modify source content, generate MDX, copy assets, or touch databases.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow running as: python scripts/check-content-source.py
_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from content_sync.config import (  # noqa: E402
    ContentArea,
    ENV_SOURCE_ROOT,
    get_source_config,
)
from content_sync.source_resolver import (  # noqa: E402
    resolve_chapter,
    resolve_module,
    scan_chapters,
    scan_lesson_markdown,
    scan_modules,
)

_AREA_LABELS = {
    ContentArea.BASIC_MATHEMATICS: "Basic Mathematics",
    ContentArea.ESSENCE_LINEAR_ALGEBRA: "Essence of Linear Algebra",
    ContentArea.SUMMATION: "Summation",
    ContentArea.PRODUCTS: "Products",
    ContentArea.CLASS_NOTES: "Quantum Mechanics Notes",
    ContentArea.SUPPLEMENTARY_NOTES: "Supplementary Notes",
    ContentArea.SHARED_EMBED: "Shared Embed Resources",
}


def _status_found(exists: bool, extra: str = "") -> str:
    if not exists:
        return "MISSING"
    return f"FOUND{extra}"


def _collect_lesson_dirs(module_dir: Path) -> list[Path]:
    if not module_dir.is_dir():
        return []
    return sorted(p for p in module_dir.iterdir() if p.is_dir())


def _relative_display(path: Path, base: Path) -> str:
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.name


def run_check(explicit_source_root: Path | str | None) -> int:
    config = get_source_config(explicit_source_root)
    root = config.source.root
    root_exists = config.source.exists()

    print("=" * 60)
    print("QUANTUM MECHANICS CONTENT SOURCE CHECK")
    print("=" * 60)
    print()
    print("Source root:")
    print(root)
    if explicit_source_root is None:
        print(f"(from QM_CONTENT_SOURCE_ROOT, or default; env key: {ENV_SOURCE_ROOT})")
    print()
    print(f"Source directory          : {_status_found(root_exists)}")
    print()

    missing_areas = 0
    if root_exists:
        for area in ContentArea:
            ap = config.area_path(area)
            label = _AREA_LABELS[area]
            print(f"{label:<26}: {_status_found(ap.exists())}")
            if not ap.exists():
                missing_areas += 1
        print()

    module_scan = scan_modules(config) if root_exists else None
    chapter_scan = scan_chapters(config) if root_exists else None

    ambiguous_lessons = 0
    ambiguous_chapters = 0
    ambiguous_modules = 0

    if module_scan is not None:
        all_nums = sorted(module_scan.by_number)
        for num in all_nums:
            paths = module_scan.by_number[num]
            if len(paths) > 1:
                ambiguous_modules += 1
                names = ", ".join(p.name for p in paths)
                print(f"Module {num:02d}                 : AMBIGUOUS ({names})")
                continue
            res = resolve_module(num, config)
            extra = " (EMPTY)" if res.is_empty else ""
            print(f"Module {num:02d}                 : {_status_found(True, extra)}")
        print()

    if chapter_scan is not None:
        for num in sorted(chapter_scan.by_number):
            paths = chapter_scan.by_number[num]
            if len(paths) > 1:
                ambiguous_chapters += 1
                names = ", ".join(p.name for p in paths)
                print(f"Essence Chapter {num:02d}        : AMBIGUOUS ({names})")
                continue
            res = resolve_chapter(num, config)
            ch_dir = res.directory
            if ch_dir is None:
                print(f"Essence Chapter {num:02d}        : MISSING")
                continue
            scan = scan_lesson_markdown(ch_dir)
            primary = (
                _relative_display(scan.primary_resolved, ch_dir)
                if scan.primary_resolved
                else "(none)"
            )
            if scan.ambiguous_primary:
                candidates = ", ".join(
                    c.relative_to_lesson for c in scan.primary_candidates
                )
                print(f"Essence Chapter {num:02d}        : FOUND")
                print(f"Primary Markdown          : AMBIGUOUS ({candidates})")
                ambiguous_lessons += 1
            else:
                print(f"Essence Chapter {num:02d}        : FOUND")
                print(f"Primary Markdown          : {primary}")
        print()

    # Representative lesson samples (ClassNotes).
    if root_exists and module_scan is not None:
        print("Representative ClassNotes lessons:")
        samples: list[tuple[int, Path]] = []
        for num in (1, 3, 5, 7):
            res = resolve_module(num, config)
            if res.directory is None:
                continue
            for lesson in _collect_lesson_dirs(res.directory)[:2]:
                samples.append((num, lesson))
        for num, lesson in samples:
            scan = scan_lesson_markdown(lesson)
            mod_dir = resolve_module(num, config).directory
            mod_name = mod_dir.name if mod_dir else f"module-{num}"
            rel_lesson = lesson.relative_to(mod_dir) if mod_dir else lesson.name
            line = f"  Module {num:02d} / {rel_lesson}: "
            if scan.ambiguous_primary:
                ambiguous_lessons += 1
                cand = ", ".join(c.relative_to_lesson for c in scan.primary_candidates)
                print(line + f"ambiguous primary ({cand})")
            elif scan.primary_resolved:
                print(
                    line
                    + _relative_display(scan.primary_resolved, lesson)
                )
            else:
                print(line + "no primary candidate")
        print()

    total_ambiguous = ambiguous_lessons + ambiguous_chapters + ambiguous_modules
    print(f"Missing paths             : {missing_areas}")
    print(f"Ambiguous candidates      : {total_ambiguous}")
    print()
    print("=" * 60)

    if not root_exists:
        return 1
    if missing_areas:
        return 2
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Read-only check of the Linefolders content source layout."
    )
    parser.add_argument(
        "--source-root",
        dest="source_root",
        help="Override content source root (precedence over QM_CONTENT_SOURCE_ROOT).",
    )
    args = parser.parse_args()
    code = run_check(args.source_root)
    raise SystemExit(code)


if __name__ == "__main__":
    main()