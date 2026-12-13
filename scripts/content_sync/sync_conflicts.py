"""Explicit conflict resolutions bound to source/destination hashes."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from content_sync.paths import resolve_sync_resolutions_path
from content_sync.sync_baseline import (
    CLASS_EQUIVALENT_SOURCE_MANAGED,
    CLASS_SOURCE_MANAGED,
)
from content_sync.sync_state import LessonSyncRecord

RESOLUTIONS_FILE = Path(__file__).with_name("sync_resolutions.json")

VALID_DECISIONS = frozenset(
    {
        "keep_website",
        "adopt_source",
        "website_managed",
        "approve_relocation",
        "defer",
        "reconcile_prepared_asset",
    }
)

SOURCE_MANAGED_CLASSIFICATIONS = frozenset(
    {CLASS_EQUIVALENT_SOURCE_MANAGED, CLASS_SOURCE_MANAGED}
)


@dataclass
class ConflictResolution:
    lesson_id: str
    decision: str
    source_sha256: str | None = None
    destination_sha256: str | None = None
    prepared_sha256: str | None = None
    asset_destination: str | None = None
    notes: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ConflictResolution:
        return cls(
            lesson_id=data["lesson_id"],
            decision=data["decision"],
            source_sha256=data.get("source_sha256"),
            destination_sha256=data.get("destination_sha256"),
            prepared_sha256=data.get("prepared_sha256"),
            asset_destination=data.get("asset_destination"),
            notes=data.get("notes", ""),
        )


def resolution_entry_digest(res: ConflictResolution) -> str:
    payload = {
        "lesson_id": res.lesson_id,
        "decision": res.decision,
        "source_sha256": res.source_sha256,
        "destination_sha256": res.destination_sha256,
        "prepared_sha256": res.prepared_sha256,
        "asset_destination": res.asset_destination,
        "notes": res.notes,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()


def load_resolutions(path: Path | None = None) -> dict[str, ConflictResolution]:
    p = resolve_sync_resolutions_path(path)
    if not p.is_file():
        return {}
    raw = json.loads(p.read_text(encoding="utf-8"))
    out: dict[str, ConflictResolution] = {}
    for row in raw.get("resolutions", []):
        res = ConflictResolution.from_dict(row)
        if res.decision not in VALID_DECISIONS:
            continue
        key = res.asset_destination or res.lesson_id
        out[key] = res
    return out


def resolution_allows_adopt(
    resolutions: dict[str, ConflictResolution],
    lesson_id: str,
    *,
    source_sha256: str | None,
    destination_sha256: str | None,
) -> bool:
    res = resolutions.get(lesson_id)
    if not res or res.decision != "adopt_source":
        return False
    if res.source_sha256 and source_sha256 and res.source_sha256 != source_sha256:
        return False
    if res.destination_sha256 and destination_sha256 and res.destination_sha256 != destination_sha256:
        return False
    return True


def resolution_allows_initial_adopt(
    resolutions: dict[str, ConflictResolution],
    rec: LessonSyncRecord | None,
    lesson_id: str,
    *,
    source_sha256: str | None,
    destination_sha256: str | None,
) -> bool:
    """Hash-bound authorization for the first adoption only (not ongoing Linefolders edits)."""
    if rec and rec.classification in SOURCE_MANAGED_CLASSIFICATIONS:
        return False
    if rec and rec.adoption_resolution_digest:
        return False
    return resolution_allows_adopt(
        resolutions,
        lesson_id,
        source_sha256=source_sha256,
        destination_sha256=destination_sha256,
    )