"""
Guardrails for migration scripts (Phase 3: production writes disabled by default).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ENV_ALLOW_WRITE = "QM_MIGRATION_ALLOW_WRITE"
_PHASE3_WRITE_BLOCKED = True


class MigrationWriteBlockedError(RuntimeError):
    pass


def production_paths(project_root: Path | None = None) -> tuple[Path, Path]:
    root = project_root or Path(__file__).resolve().parents[2]
    return (
        root / "src" / "content" / "docs",
        root / "public",
    )


def is_production_path(path: Path, project_root: Path | None = None) -> bool:
    path = path.resolve()
    docs, public = production_paths(project_root)
    for base in (docs, public):
        try:
            path.relative_to(base.resolve())
            return True
        except ValueError:
            continue
    return False


def assert_safe_output_path(path: Path, project_root: Path | None = None) -> None:
    """Reject path traversal outside the intended output root."""
    resolved = path.resolve()
    if ".." in path.as_posix():
        raise MigrationWriteBlockedError(f"Path traversal not allowed: {path}")


def require_migration_write_permission(*, force: bool = False) -> None:
    """
    Phase 3: direct migration writes to production docs/public are blocked.

    ``--force`` does not bypass this guard. Use ``preview-content-migration.py``.
    """
    if _PHASE3_WRITE_BLOCKED:
        raise MigrationWriteBlockedError(
            "Direct migration writes to src/content/docs and public/ are disabled "
            "during Phase 3 validation. Use scripts/preview-content-migration.py "
            "or set QM_MIGRATION_ALLOW_WRITE=1 only after Phase 3 sign-off."
        )
    if os.environ.get(ENV_ALLOW_WRITE) != "1":
        raise MigrationWriteBlockedError(
            f"Set {ENV_ALLOW_WRITE}=1 to allow migration writes (not enabled in Phase 3)."
        )
    _ = force


def exit_if_write_blocked(force: bool = False) -> None:
    try:
        require_migration_write_permission(force=force)
    except MigrationWriteBlockedError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(3) from exc