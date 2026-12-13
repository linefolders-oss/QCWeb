"""
Discovery exclusions and optional overrides.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

OVERRIDES_FILE = Path(__file__).with_name("discovery_overrides.json")

SKIP_DIRECTORY_NAMES = frozenset(
    {
        ".git",
        ".vscode",
        ".crossnote",
        "node_modules",
        "__pycache__",
        "source-material",
        "_tools",
        "embed",
    }
)

SOURCE_ONLY_EXTENSIONS = frozenset({".txt", ".pdf"})

ASSET_DIRECTORY_NAMES = frozenset(
    {"animations", "images", "assets", "interactive", "practice"}
)


@dataclass
class DiscoveryOverrides:
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def exclude_paths(self) -> set[str]:
        return {p.replace("\\", "/") for p in self.raw.get("exclude_paths", [])}

    @property
    def include_paths(self) -> set[str]:
        return {p.replace("\\", "/") for p in self.raw.get("include_paths", [])}

    @property
    def slug_overrides(self) -> dict[str, str]:
        return dict(self.raw.get("slug_overrides", {}))

    @property
    def assign_to_lesson(self) -> dict[str, str]:
        """Map source markdown rel path -> existing lesson slug."""
        return dict(self.raw.get("assign_to_lesson", {}))


def load_discovery_overrides(path: Path | None = None) -> DiscoveryOverrides:
    p = path or OVERRIDES_FILE
    if not p.is_file():
        return DiscoveryOverrides()
    data = json.loads(p.read_text(encoding="utf-8"))
    return DiscoveryOverrides(raw=data)


def validate_override_paths(overrides: DiscoveryOverrides, source_root: Path) -> list[str]:
    issues: list[str] = []
    for rel in overrides.exclude_paths | overrides.include_paths:
        if ".." in rel:
            issues.append(f"Override path traversal rejected: {rel}")
            continue
        if rel and not (source_root / rel).exists():
            issues.append(f"Override path not found: {rel}")
    for rel in overrides.assign_to_lesson:
        if ".." in rel:
            issues.append(f"assign_to_lesson traversal rejected: {rel}")
    return issues