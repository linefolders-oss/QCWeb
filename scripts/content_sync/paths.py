"""Repository path resolution with test overrides (never write to production state in fixtures)."""

from __future__ import annotations

import os
from pathlib import Path

ENV_REGISTRY_PATH = "QM_CONTENT_REGISTRY_PATH"
ENV_SYNC_STATE_PATH = "QM_CONTENT_SYNC_STATE_PATH"
ENV_SYNC_RESOLUTIONS_PATH = "QM_SYNC_RESOLUTIONS_PATH"

_PKG = Path(__file__).resolve().parent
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