"""Repository path resolution with test overrides (never write to production state in fixtures)."""

from __future__ import annotations

import os
from pathlib import Path

ENV_REGISTRY_PATH = "QM_CONTENT_REGISTRY_PATH"
ENV_SYNC_STATE_PATH = "QM_CONTENT_SYNC_STATE_PATH"
ENV_SYNC_RESOLUTIONS_PATH = "QM_SYNC_RESOLUTIONS_PATH"
ENV_SYNC_JOURNAL_PATH = "QM_SYNC_JOURNAL_PATH"

_PKG = Path(__file__).resolve().parent
_PRODUCTION_ROOT = _PKG.parents[1]

DEFAULT_REGISTRY_FILE = _PKG / "registered_content_map.json"
DEFAULT_STATE_FILE = _PKG / "sync_state.json"


def resolve_registry_path(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit
    override = os.environ.get(ENV_REGISTRY_PATH)
    if override:
        return Path(override)
    return DEFAULT_REGISTRY_FILE


def resolve_sync_state_path(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit
    override = os.environ.get(ENV_SYNC_STATE_PATH)
    if override:
        return Path(override)
    return DEFAULT_STATE_FILE


def resolve_sync_resolutions_path(explicit: Path | None = None) -> Path:
    if explicit is not None:
        return explicit
    override = os.environ.get(ENV_SYNC_RESOLUTIONS_PATH)
    if override:
        return Path(override)
    return _PKG / "sync_resolutions.json"


def resolve_sync_journal_path(*, project_root: Path | None = None) -> Path:
    override = os.environ.get(ENV_SYNC_JOURNAL_PATH)
    if override:
        return Path(override)
    root = (project_root or _PRODUCTION_ROOT).resolve()
    if root != _PRODUCTION_ROOT.resolve():
        journal = root / ".content-sync" / "sync_journal.json"
        journal.parent.mkdir(parents=True, exist_ok=True)
        return journal
    return _PKG / "sync_journal.json"