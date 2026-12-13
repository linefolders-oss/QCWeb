"""Discover learning assets for mapped and discovered lessons."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

from content_sync.config import ContentSourceConfig
from content_sync.discovery_config import ASSET_DIRECTORY_NAMES, SKIP_DIRECTORY_NAMES
from content_sync.html_dependencies import collect_local_dependencies
from content_sync.asset_manifest import (
    AssetComparisonStatus,
    AssetManifestEntry,
    AssetProcessing,
    AssetType,
    SharedAssetStatus,
)
from content_sync.mapping import ContentMapEntry
from content_sync.assets import prepared_html_bytes, semantic_prepared_html_sha256

SUPPORTED_ASSET_EXTENSIONS = frozenset(
    {
        ".html",
        ".htm",
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".svg",
        ".webp",
        ".css",
        ".js",
        ".mjs",
        ".json",
        ".csv",
        ".woff",
        ".woff2",
        ".ttf",
        ".otf",
        ".eot",
        ".mp3",
        ".mp4",
        ".webm",
        ".wasm",
    }
)

EXCLUDE_FILE_NAMES = frozenset(
    {
        ".env",
        ".env.local",
        "credentials.json",
        "package-lock.json",
    }
)

EXCLUDE_EXTENSIONS = frozenset({".py", ".pyc", ".pyo", ".txt", ".pdf", ".md", ".map"})


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def asset_type_for(path: Path) -> AssetType:
    ext = path.suffix.lower()
    if ext in (".html", ".htm"):
        return AssetType.HTML
    if ext in (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"):
        return AssetType.IMAGE
    if ext in (".js", ".mjs"):
        return AssetType.JAVASCRIPT
    if ext == ".css":
        return AssetType.CSS
    if ext in (".json", ".csv"):
        return AssetType.DATA
    if ext in (".woff", ".woff2", ".ttf", ".otf", ".eot"):
        return AssetType.FONT
    return AssetType.OTHER


def lesson_source_directory(entry: ContentMapEntry, config: ContentSourceConfig) -> Path | None:
    rel = entry.raw.get("source_directory")
    if not rel:
        return None
    return config.source.root / rel


def destination_assets_rel(entry: ContentMapEntry) -> str:
    return (entry.raw.get("destination_assets") or "").replace("\\", "/").strip("/")


def map_source_asset_to_destination(
    source_file: Path,
    lesson_dir: Path,
    destination_assets: str,
) -> str:
    """Map a file under lesson_dir to a public/ relative destination."""
    rel = source_file.relative_to(lesson_dir).as_posix()
    dest_base = destination_assets.strip("/")
    parts = Path(rel).parts
    if len(parts) >= 2:
        subdir = parts[0]
        remainder = "/".join(parts[1:])
    else:
        subdir = ""
        remainder = parts[0]

    if subdir == "assets" and dest_base.endswith("/assets"):
        return f"{dest_base}/{remainder}"
    if subdir == "assets" and dest_base.split("/")[-1] == "assets":
        return f"{dest_base}/{remainder}"
    # Supplementary / legacy: assets/images/<file> → <dest_base>/<file> when dest is …/images
    if subdir == "assets" and dest_base.endswith("/images"):
        if remainder.startswith("images/"):
            return f"{dest_base}/{remainder[len('images/'):]}"
        return f"{dest_base}/{remainder}"
    return f"{dest_base}/{rel}"


def _should_include_file(path: Path) -> bool:
    if path.name in EXCLUDE_FILE_NAMES or path.name.startswith("."):
        return False
    ext = path.suffix.lower()
    if ext in EXCLUDE_EXTENSIONS:
        return False
    if ext and ext not in SUPPORTED_ASSET_EXTENSIONS:
        return False
    return path.is_file()


def _walk_asset_tree(directory: Path, source_root: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    files: list[Path] = []
    for item in directory.rglob("*"):
        if item.is_dir():
            if item.name in SKIP_DIRECTORY_NAMES or item.name.startswith("."):
                continue
            continue
        if not _should_include_file(item):
            continue
        try:
            item.relative_to(source_root)
        except ValueError:
            continue
        parts = item.relative_to(source_root).parts
        if any(p in SKIP_DIRECTORY_NAMES for p in parts):
            continue
        files.append(item)
    return sorted(files)


def discover_lesson_asset_files(
    entry: ContentMapEntry,
    config: ContentSourceConfig,
    *,
    extra_asset_dirs: list[str] | None = None,
) -> tuple[list[Path], set[str], list[str]]:
    """
    Return (source files, asset directory rel paths used, warnings).
    """
    warnings: list[str] = []
    lesson_dir = lesson_source_directory(entry, config)
    if lesson_dir is None or not lesson_dir.is_dir():
        return [], set(), ["missing_lesson_directory"]

    seen_files: dict[str, Path] = {}
    dirs_used: set[str] = set()

    scan_roots: list[Path] = []
    for name in ASSET_DIRECTORY_NAMES:
        p = lesson_dir / name
        if p.is_dir() and any(p.iterdir()):
            scan_roots.append(p)
            try:
                dirs_used.add(_rel(config.source.root, p))
            except ValueError:
                pass

    if extra_asset_dirs:
        for rel in extra_asset_dirs:
            p = config.source.root / rel
            if p.is_dir():
                scan_roots.append(p)
                dirs_used.add(rel.replace("\\", "/"))

    for root in scan_roots:
        for f in _walk_asset_tree(root, config.source.root):
            seen_files[_rel(config.source.root, f)] = f

    # Static HTML dependency closure (only within lesson tree or scan roots)
    html_files = [p for p in seen_files.values() if p.suffix.lower() in (".html", ".htm")]
    lesson_resolved = lesson_dir.resolve()
    for html in html_files:
        deps, dep_warn = collect_local_dependencies(html)
        for w in dep_warn:
            if w == "dynamic_import_not_resolved":
                warnings.append(f"{_rel(config.source.root, html)}:dynamic_import")
            else:
                warnings.append(f"{_rel(config.source.root, html)}:{w}")
        for dep in deps:
            try:
                dep.relative_to(lesson_resolved)
            except ValueError:
                warnings.append(f"dependency_outside_lesson:{_rel(config.source.root, dep)}")
                continue
            if not _should_include_file(dep):
                continue
            seen_files[_rel(config.source.root, dep)] = dep

    return sorted(seen_files.values(), key=lambda p: p.as_posix()), dirs_used, warnings


def build_manifest_entry(
    source_file: Path,
    entry: ContentMapEntry,
    config: ContentSourceConfig,
    lesson_dir: Path,
    project_root: Path,
) -> AssetManifestEntry:
    source_rel = _rel(config.source.root, source_file)
    dest_assets = destination_assets_rel(entry)
    dest_rel = map_source_asset_to_destination(source_file, lesson_dir, dest_assets)
    atype = asset_type_for(source_file)
    processing = (
        AssetProcessing.PATCH_AND_COPY
        if atype == AssetType.HTML
        else AssetProcessing.COPY
    )

    size = source_file.stat().st_size
    source_hash = sha256_file(source_file)
    if atype == AssetType.HTML:
        prepared_hash = semantic_prepared_html_sha256(source_file)
    else:
        prepared_hash = source_hash

    prod_path = project_root / "public" / dest_rel
    dest_exists = prod_path.is_file()
    if dest_exists and atype == AssetType.HTML:
        dest_hash = semantic_prepared_html_sha256(prod_path)
    elif dest_exists:
        dest_hash = sha256_file(prod_path)
    else:
        dest_hash = None

    status = AssetComparisonStatus.NEW_ASSET
    if not source_file.is_file():
        status = AssetComparisonStatus.MISSING_SOURCE
    elif not dest_exists:
        status = AssetComparisonStatus.NEW_ASSET
    elif dest_hash == prepared_hash:
        status = AssetComparisonStatus.IDENTICAL
    elif dest_hash == source_hash and atype == AssetType.HTML:
        status = AssetComparisonStatus.PREPARED_DIFFERENCE
    elif dest_hash != prepared_hash:
        if dest_hash == source_hash:
            status = AssetComparisonStatus.WEBSITE_MODIFIED
        else:
            status = AssetComparisonStatus.PREPARED_DIFFERENCE

    dep_rows: list[dict[str, str]] = []
    if atype == AssetType.HTML and source_file.is_file():
        deps, _ = collect_local_dependencies(source_file)
        lesson_resolved = lesson_dir.resolve()
        for dep in deps:
            try:
                dep.relative_to(lesson_resolved)
            except ValueError:
                continue
            dep_rows.append(
                {
                    "path": _rel(config.source.root, dep),
                    "sha256": sha256_file(dep),
                }
            )
        dep_rows.sort(key=lambda d: d["path"])

    return AssetManifestEntry(
        source=source_rel,
        destination=dest_rel,
        asset_type=atype,
        processing=processing,
        owner_lesson_id=entry.slug,
        associated_lesson_ids=[entry.slug],
        module_number=entry.raw.get("module"),
        chapter_number=entry.raw.get("chapter"),
        shared=SharedAssetStatus.OWNED,
        comparison_status=status,
        source_size=size,
        source_sha256=source_hash,
        prepared_sha256=prepared_hash,
        destination_sha256=dest_hash,
        destination_exists=dest_exists,
        dependencies=dep_rows,
    )


def windows_collision_key(dest_rel: str) -> str:
    return dest_rel.replace("/", os.sep).lower()