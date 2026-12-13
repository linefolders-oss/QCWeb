"""Deprecated one-off pilot script — superseded by migrate-essence-chapter + content map."""
from __future__ import annotations

import sys


def main() -> int:
    print(
        "build-01-vectors-mdx.py is deprecated. "
        "Use scripts/preview-content-migration.py --chapter 1 or "
        "scripts/migrate-essence-chapter.py after Phase 3 sign-off.",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())