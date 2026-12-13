"""Persistent incremental synchronization state (JSON, portable relative paths)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from content_sync.paths import DEFAULT_STATE_FILE, resolve_sync_state_path
from content_sync.sync_fingerprints import converter_fingerprint, mapping_fingerprint

STATE_VERSION = 1
STATE_FILE = DEFAULT_STATE_FILE
JOURNAL_FILE = Path(__file__).with_name("sync_journal.json")
LOCK_FILE = Path(__file__).with_name(".sync.lock")


class SyncStateError(RuntimeError):
    pass


@dataclass
class LessonSyncRecord:
    lesson_id: str
    area: str = ""
    module: int | None = None
    chapter: int | None = None
    classification: str = "unverified"
    conversion_profile: str = ""
    source_directory: str = ""
    source_markdown: str = ""
    destination_mdx: str = ""
    destination_assets: str = ""
    source_sha256: str | None = None
    prepared_body_sha256: str | None = None
    published_mdx_sha256: str | None = None
    asset_destinations: dict[str, str] = field(default_factory=dict)
    asset_source_hashes: dict[str, str] = field(default_factory=dict)
    sync_status: str = "baseline_pending"
    adoption_resolution_digest: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "lesson_id": self.lesson_id,
            "area": self.area,
            "module": self.module,
            "chapter": self.chapter,
            "classification": self.classification,
            "conversion_profile": self.conversion_profile,
            "source_directory": self.source_directory,
            "source_markdown": self.source_markdown,
            "destination_mdx": self.destination_mdx,
            "destination_assets": self.destination_assets,
            "source_sha256": self.source_sha256,
            "prepared_body_sha256": self.prepared_body_sha256,
            "published_mdx_sha256": self.published_mdx_sha256,
            "asset_destinations": self.asset_destinations,
            "asset_source_hashes": self.asset_source_hashes,
            "sync_status": self.sync_status,
            "adoption_resolution_digest": self.adoption_resolution_digest,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LessonSyncRecord:
        return cls(
            lesson_id=data["lesson_id"],
            area=data.get("area", ""),
            module=data.get("module"),
            chapter=data.get("chapter"),
            classification=data.get("classification", "unverified"),
            conversion_profile=data.get("conversion_profile", ""),
            source_directory=data.get("source_directory", ""),
            source_markdown=data.get("source_markdown", ""),
            destination_mdx=data.get("destination_mdx", ""),
            destination_assets=data.get("destination_assets", ""),
            source_sha256=data.get("source_sha256"),
            prepared_body_sha256=data.get("prepared_body_sha256"),
            published_mdx_sha256=data.get("published_mdx_sha256"),
            asset_destinations=dict(data.get("asset_destinations", {})),
            asset_source_hashes=dict(data.get("asset_source_hashes", {})),
            sync_status=data.get("sync_status", "baseline_pending"),
            adoption_resolution_digest=data.get("adoption_resolution_digest"),
        )


@dataclass
class SyncState:
    version: int = STATE_VERSION
    schema: str = "qm-content-sync-state"
    converter_fingerprint: str = ""
    mapping_fingerprint: str = ""
    lessons: dict[str, LessonSyncRecord] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "schema": self.schema,
            "converter_fingerprint": self.converter_fingerprint,
            "mapping_fingerprint": self.mapping_fingerprint,
            "lessons": {k: v.to_dict() for k, v in sorted(self.lessons.items())},
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SyncState:
        if data.get("schema") != "qm-content-sync-state":
            raise SyncStateError(f"Unsupported schema: {data.get('schema')}")
        ver = data.get("version")
        if ver is None or int(ver) != STATE_VERSION:
            raise SyncStateError(f"Unsupported state version: {ver}")
        lessons = {
            k: LessonSyncRecord.from_dict(v) for k, v in data.get("lessons", {}).items()
        }
        return cls(
            version=STATE_VERSION,
            converter_fingerprint=data.get("converter_fingerprint", ""),
            mapping_fingerprint=data.get("mapping_fingerprint", ""),
            lessons=lessons,
        )


def load_sync_state(path: Path | None = None) -> SyncState | None:
    p = resolve_sync_state_path(path)
    if not p.is_file():
        return None
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SyncStateError(f"Corrupted sync state: {p}") from exc
    return SyncState.from_dict(data)


def save_sync_state(state: SyncState, path: Path | None = None) -> None:
    p = resolve_sync_state_path(path)
    p.write_text(json.dumps(state.to_dict(), indent=2) + "\n", encoding="utf-8")


def empty_state() -> SyncState:
    return SyncState(
        converter_fingerprint=converter_fingerprint(),
        mapping_fingerprint=mapping_fingerprint(),
    )