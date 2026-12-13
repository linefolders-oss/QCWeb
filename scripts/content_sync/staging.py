"""Safe staging directories for asset preview (never production paths)."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from content_sync.write_guard import MigrationWriteBlockedError, production_paths, is_production_path


def staging_layout(staging_root: Path) -> tuple[Path, Path]:
    """Return (docs_root, public_root) under staging."""
    root = staging_root.resolve()
    return root / "src" / "content" / "docs", root / "public"


def assert_safe_staging_root(staging_root: Path, project_root: Path | None = None) -> Path:
    """
    Reject staging inside production docs/public or path traversal.
    Staging may not be the project public/ or src/content/docs tree.
    """
    if ".." in staging_root.parts:
        raise MigrationWriteBlockedError(f"Path traversal not allowed in staging root: {staging_root}")

    resolved = staging_root.resolve()
    root = project_root or Path(__file__).resolve().parents[2]
    docs, public = production_paths(root)

    if is_production_path(resolved, root):
        raise MigrationWriteBlockedError(
            f"Staging root cannot be inside production docs/public: {resolved}"
        )
    if resolved == docs.resolve() or resolved == public.resolve():
        raise MigrationWriteBlockedError(f"Staging root cannot be production content path: {resolved}")

    # Reject staging that is a parent of production (would allow writing into public via subpath)
    for prod in (docs, public):
        try:
            prod.resolve().relative_to(resolved)
            if resolved != prod.resolve().parent and resolved not in prod.parents:
                pass
        except ValueError:
            continue
        else:
            raise MigrationWriteBlockedError(
                f"Staging root contains production path {prod}; choose a separate directory."
            )

    if os.name == "nt":
        _reject_production_junction_target(staging_root, docs, public)

    return resolved


def _reject_production_junction_target(staging_root: Path, docs: Path, public: Path) -> None:
    """Best-effort: resolved path must not equal production when staging is a link."""
    resolved = staging_root.resolve()
    for prod in (docs.resolve(), public.resolve()):
        if resolved == prod:
            raise MigrationWriteBlockedError("Staging root resolves to a production directory.")


def temporary_staging_dir(*, keep: bool = False) -> tempfile.TemporaryDirectory[str]:
    """Create a temp staging directory (cleaned up unless keep=True via caller retention)."""
    return tempfile.TemporaryDirectory(prefix="qm-asset-stage-")