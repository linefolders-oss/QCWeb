"""SHA-256 inventory of production sync paths for test isolation guards."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
_SYNC_PKG = _ROOT / "scripts" / "content_sync"

PILOT_MDX = (
    _ROOT
    / "src/content/docs/basic-mathematics/essence-linear-algebra"
    / "05-three-dimensional-linear-transformations.mdx"
)
MODULE_10_DOCS = _ROOT / "src/content/docs/quantum-mechanics/module-10-future-module"
MODULE_10_PUBLIC = _ROOT / "public/quantum-mechanics/module-10-future-module"
SYNC_BACKUPS = _ROOT / ".sync_backups"

TRACKED_FILES = (
    _SYNC_PKG / "registered_content_map.json",
    _SYNC_PKG / "sync_state.json",
    _SYNC_PKG / "sync_journal.json",
    _SYNC_PKG / "sync_resolutions.json",
    PILOT_MDX,
)


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def capture_production_inventory() -> dict:
    files: dict[str, str | None] = {}
    for path in TRACKED_FILES:
        files[str(path.relative_to(_ROOT))] = sha256_file(path)
    extras: dict[str, object] = {
        "module_10_docs_exists": MODULE_10_DOCS.is_dir(),
        "module_10_public_exists": MODULE_10_PUBLIC.is_dir(),
        "module_10_doc_files": sorted(
            p.relative_to(_ROOT).as_posix()
            for p in MODULE_10_DOCS.rglob("*")
            if p.is_file()
        )
        if MODULE_10_DOCS.is_dir()
        else [],
        "module_10_public_files": sorted(
            p.relative_to(_ROOT).as_posix()
            for p in MODULE_10_PUBLIC.rglob("*")
            if p.is_file()
        )
        if MODULE_10_PUBLIC.is_dir()
        else [],
        "sync_backup_files": sorted(
            p.relative_to(_ROOT).as_posix() for p in SYNC_BACKUPS.rglob("*") if p.is_file()
        )
        if SYNC_BACKUPS.is_dir()
        else [],
    }
    return {"files": files, "extras": extras}


def diff_inventories(before: dict, after: dict) -> list[str]:
    issues: list[str] = []
    for key, b_hash in before["files"].items():
        a_hash = after["files"].get(key)
        if b_hash != a_hash:
            issues.append(f"file hash changed: {key} ({b_hash} -> {a_hash})")
    for key in ("module_10_docs_exists", "module_10_public_exists"):
        if before["extras"].get(key) != after["extras"].get(key):
            issues.append(f"{key}: {before['extras'].get(key)} -> {after['extras'].get(key)}")
    for list_key in ("module_10_doc_files", "module_10_public_files", "sync_backup_files"):
        if before["extras"].get(list_key) != after["extras"].get(list_key):
            issues.append(f"{list_key} changed")
    return issues


def write_inventory(path: Path, inv: dict) -> None:
    path.write_text(json.dumps(inv, indent=2) + "\n", encoding="utf-8")