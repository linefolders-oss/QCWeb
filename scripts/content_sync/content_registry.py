"""Persistent registration for lessons published after the original 64-entry map."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from content_sync.mapping import ContentMapEntry
from content_sync.paths import DEFAULT_REGISTRY_FILE, resolve_registry_path

REGISTRY_FILE = DEFAULT_REGISTRY_FILE
REGISTRY_VERSION = 1


class ContentRegistryError(RuntimeError):
    pass


def load_registry(path: Path | None = None) -> dict[str, Any]:
    p = resolve_registry_path(path)
    if not p.is_file():
        return {"version": REGISTRY_VERSION, "schema": "qm-registered-content", "entries": []}
    data = json.loads(p.read_text(encoding="utf-8"))
    if data.get("schema") != "qm-registered-content":
        raise ContentRegistryError(f"Unsupported registry schema: {data.get('schema')}")
    return data


def save_registry(data: dict[str, Any], path: Path | None = None) -> None:
    p = resolve_registry_path(path)
    data["version"] = REGISTRY_VERSION
    data["schema"] = "qm-registered-content"
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def entries_by_slug(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {e["slug"]: e for e in data.get("entries", []) if e.get("slug")}


def registration_from_entry(
    entry: ContentMapEntry,
    *,
    ownership: str = "source_managed",
    sidebar_order: int | None = None,
    module_title: str | None = None,
) -> dict[str, Any]:
    slug = entry.slug
    return {
        "slug": slug,
        "lesson_id": slug,
        "area": entry.raw.get("area", ""),
        "module": entry.raw.get("module"),
        "chapter": entry.raw.get("chapter"),
        "role": entry.raw.get("role", "lesson"),
        "lesson_title": entry.raw.get("title") or slug.split("/")[-1],
        "module_title": module_title,
        "source_directory": entry.raw.get("source_directory", ""),
        "source_markdown": entry.raw.get("source_markdown", ""),
        "destination_mdx": entry.raw.get("destination_mdx", ""),
        "destination_assets": entry.raw.get("destination_assets", ""),
        "conversion_profile": entry.conversion_profile,
        "mapping_status": entry.raw.get("mapping_status", "registered"),
        "ownership_classification": ownership,
        "sidebar_order": sidebar_order,
        "registered_at_version": REGISTRY_VERSION,
    }


def infer_sidebar_order(entry: ContentMapEntry) -> int | None:
    order = entry.raw.get("sidebar_order")
    if isinstance(order, int):
        return order
    src_dir = entry.raw.get("source_directory", "")
    for part in Path(src_dir.replace("\\", "/")).parts:
        m = __import__("re").match(r"^(\d{1,3})\b", part)
        if m:
            return int(m.group(1))
    return None


def register_published_lesson(
    record: dict[str, Any],
    *,
    registry_path: Path | None = None,
) -> None:
    data = load_registry(registry_path)
    slug = record["slug"]
    by_slug = entries_by_slug(data)
    if slug in by_slug:
        existing = by_slug[slug]
        if existing.get("destination_mdx") != record.get("destination_mdx"):
            raise ContentRegistryError(
                f"Registry slug collision: {slug} already maps to {existing.get('destination_mdx')}"
            )
        by_slug[slug] = {**existing, **record}
    else:
        by_slug[slug] = record
    data["entries"] = sorted(by_slug.values(), key=lambda e: e["slug"])
    save_registry(data, registry_path)


def unregister_lesson(slug: str, *, registry_path: Path | None = None) -> None:
    data = load_registry(registry_path)
    data["entries"] = [e for e in data.get("entries", []) if e.get("slug") != slug]
    save_registry(data, registry_path)


def snapshot_registry(registry_path: Path | None = None) -> str:
    data = load_registry(registry_path)
    return json.dumps(data, sort_keys=True)


def restore_registry_snapshot(snapshot: str, registry_path: Path | None = None) -> None:
    data = json.loads(snapshot)
    save_registry(data, registry_path)