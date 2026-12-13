"""
Load and validate explicit source-to-destination lesson mappings.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from content_sync.config import ContentSourceConfig, get_source_config

MAP_FILE = Path(__file__).with_name("existing_content_map.json")


@dataclass
class ContentMapEntry:
    raw: dict[str, Any]

    @property
    def slug(self) -> str:
        return self.raw["slug"]

    @property
    def conversion_profile(self) -> str:
        return self.raw["conversion_profile"]

    @property
    def mapping_status(self) -> str:
        return self.raw.get("mapping_status", "linefolders_verified")

    @property
    def role(self) -> str:
        return self.raw.get("role", "lesson")

    def source_markdown_path(self, config: ContentSourceConfig) -> Path | None:
        rel_dir = self.raw.get("source_directory", "")
        rel_md = self.raw.get("source_markdown", "")
        if not rel_dir or not rel_md:
            return None
        return config.source.root / Path(rel_dir) / rel_md

    def destination_mdx_path(self, project_root: Path) -> Path:
        return project_root / "src" / "content" / "docs" / self.raw["destination_mdx"]

    def destination_assets_path(self, project_root: Path) -> Path:
        rel = self.raw.get("destination_assets", "")
        return project_root / "public" / rel if rel else project_root / "public"


@dataclass
class ContentMap:
    version: int
    entries: list[ContentMapEntry]
    excluded_modules: list[dict[str, Any]] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)

    def by_slug(self) -> dict[str, ContentMapEntry]:
        return {e.slug: e for e in self.entries}

    def filter_module(self, module: int) -> list[ContentMapEntry]:
        return [e for e in self.entries if e.raw.get("module") == module]

    def filter_chapter(self, chapter: int) -> list[ContentMapEntry]:
        return [e for e in self.entries if e.raw.get("chapter") == chapter]

    def trackable_lesson_entries(self) -> list[ContentMapEntry]:
        return [e for e in self.entries if e.role in ("lesson", "supplement")]


def load_content_map(path: Path | None = None) -> ContentMap:
    map_path = path or MAP_FILE
    data = json.loads(map_path.read_text(encoding="utf-8"))
    entries = [ContentMapEntry(raw=row) for row in data["entries"]]
    return ContentMap(
        version=data.get("version", 1),
        entries=entries,
        excluded_modules=data.get("excluded_modules", []),
    )


def validate_content_map(
    content_map: ContentMap,
    config: ContentSourceConfig | None = None,
    *,
    project_root: Path | None = None,
) -> ContentMap:
    config = config or get_source_config()
    root = project_root or Path(__file__).resolve().parents[2]
    slug_seen: dict[str, str] = {}
    dest_seen: dict[str, str] = {}

    for entry in content_map.entries:
        if entry.slug in slug_seen:
            content_map.issues.append(
                f"Duplicate slug {entry.slug} ({slug_seen[entry.slug]} vs {entry.mapping_status})"
            )
        slug_seen[entry.slug] = entry.mapping_status

        dest = entry.raw["destination_mdx"]
        if dest in dest_seen:
            content_map.issues.append(f"Duplicate destination_mdx: {dest}")
        dest_seen[dest] = entry.slug

        status = entry.mapping_status
        if status in ("website_primary", "transcript_reference_only"):
            continue
        if status == "linefolders_empty_source":
            src = entry.source_markdown_path(config)
            if src is None or not src.is_file():
                continue
        src = entry.source_markdown_path(config)
        if src is None:
            content_map.issues.append(f"Missing source path for {entry.slug}")
            continue
        if not src.is_file() and status not in ("linefolders_empty_source",):
            content_map.issues.append(f"Source markdown missing for {entry.slug}: {src}")

        dest_path = entry.destination_mdx_path(root)
        if not dest_path.is_file():
            content_map.issues.append(f"Website MDX missing for {entry.slug}: {dest_path}")

    return content_map