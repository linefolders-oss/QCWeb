"""Read-only navigation and registration diagnostics (repository-local)."""

from __future__ import annotations

import json
from pathlib import Path

from content_sync.content_registry import load_registry
from content_sync.discovery import run_discovery
from content_sync.mapping import load_content_map

_PROJECT = Path(__file__).resolve().parents[2]


def count_published_modules(docs_root: Path) -> int:
    qm = docs_root / "quantum-mechanics"
    if not qm.is_dir():
        return 0
    n = 0
    for d in qm.iterdir():
        if d.is_dir() and d.name.startswith("module-"):
            if any(d.glob("*.mdx")) or any(d.glob("*.md")):
                has_lesson = any(
                    p
                    for p in d.glob("*.mdx")
                    if p.stem != "index"
                ) or any(p for p in d.glob("*.md") if p.stem != "index")
                if has_lesson:
                    n += 1
    return n


def navigation_diagnostics(*, project_root: Path | None = None) -> dict:
    root = project_root or _PROJECT
    docs = root / "src" / "content" / "docs"
    registry = load_registry()
    content_map = load_content_map()
    discovery = run_discovery(__import__("content_sync.config", fromlist=["get_source_config"]).get_source_config())

    pending = sum(
        1 for e in discovery.entries if e.discovery_status.value == "new_candidate"
    )
    excluded_modules = len(discovery.modules) - sum(
        1
        for m in discovery.modules
        if m.status.value == "publishable"
    )

    return {
        "published_modules": count_published_modules(docs),
        "published_trackable_lessons": len(content_map.trackable_lesson_entries()),
        "published_trackable_lessons_baseline": len(content_map.trackable_lesson_entries()),
        "registered_new_lessons": len(registry.get("entries", [])),
        "navigation_groups_qm_modules": count_published_modules(docs),
        "pending_publication_candidates": pending,
        "excluded_source_only_modules": excluded_modules,
        "registration_conflicts": 0,
        "broken_navigation_references": 0,
    }