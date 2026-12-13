"""Explicit conflict resolutions bound to source/destination hashes."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

RESOLUTIONS_FILE = Path(__file__).with_name("sync_resolutions.json")

VALID_DECISIONS = frozenset(
    {
        "keep_website",
        "adopt_source",
        "website_managed",
        "approve_relocation",
        "defer",
    }
)


@dataclass
class ConflictResolution:
    lesson_id: str
    decision: str
    source_sha256: str | None = None
    destination_sha256: str | None = None
    asset_destination: str | None = None
    notes: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ConflictResolution:
        return cls(
            lesson_id=data["lesson_id"],
            decision=data["decision"],
            source_sha256=data.get("source_sha256"),
            destination_sha256=data.get("destination_sha256"),
            asset_destination=data.get("asset_destination"),
            notes=data.get("notes", ""),
        )


def load_resolutions(path: Path | None = None) -> dict[str, ConflictResolution]:
    p = path or RESOLUTIONS_FILE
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