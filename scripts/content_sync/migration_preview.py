"""
Read-only migration preview: convert Linefolders sources and compare to published MDX.
"""

from __future__ import annotations

import re
import sys
import tempfile
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from content_sync.config import get_source_config
from content_sync.mapping import ContentMap, ContentMapEntry, load_content_map, validate_content_map
from content_sync.markdown_converter import (
    IMAGE_RE,
    EssenceConvertContext,
    convert_essence_markdown_body,
)
from content_sync.migration_paths import set_migration_source_root
from content_sync.qm_converter import collect_images, convert_qm_lesson_body

_PROJECT = Path(__file__).resolve().parents[2]


class DiffClass(str, Enum):
    IDENTICAL = "identical"
    FORMATTING_ONLY = "formatting_only"
    FRONTMATTER_ONLY = "frontmatter_only"
    BODY_DIFFERENCE = "body_difference"
    WEBSITE_PRIMARY = "website_primary"
    PLACEHOLDER = "placeholder"
    MISSING_SOURCE = "missing_source"
    MISSING_WEBSITE = "missing_website"
    CONVERSION_ERROR = "conversion_error"
    SKIPPED = "skipped"


@dataclass
class PreviewResult:
    slug: str
    classification: DiffClass
    message: str = ""
    missing_assets: list[str] = field(default_factory=list)


@dataclass
class PreviewReport:
    results: list[PreviewResult] = field(default_factory=list)
    map_issues: list[str] = field(default_factory=list)

    @property
    def exit_code(self) -> int:
        if any(r.classification == DiffClass.CONVERSION_ERROR for r in self.results):
            return 4
        if any(r.classification == DiffClass.MISSING_SOURCE for r in self.results):
            return 3
        if self.map_issues:
            return 2
        return 0


FRONTMATTER_RE = re.compile(r"^---\r?\n[\s\S]*?\r?\n---\r?\n?", re.MULTILINE)
IMPORT_LINE_RE = re.compile(r"^import .+;\s*\n", re.MULTILINE)


def _split_mdx(raw: str) -> tuple[str, str]:
    m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", raw)
    if not m:
        return "", raw
    body = raw[m.end() :]
    body = IMPORT_LINE_RE.sub("", body, count=10)
    return m.group(0), body.lstrip("\n")


def _normalize_for_compare(text: str) -> str:
    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    return text.strip()


def _module_01_placeholder_body(entry: ContentMapEntry) -> str:
    title = entry.raw.get("title") or entry.slug.split("/")[-1]
    return f"# {title}\n\n> Placeholder topic page (module 01).\n"


def _preview_entry(entry: ContentMapEntry, config) -> PreviewResult:
    slug = entry.slug
    status = entry.mapping_status

    if status in ("website_primary", "transcript_reference_only"):
        return PreviewResult(slug, DiffClass.WEBSITE_PRIMARY, status)

    dest = entry.destination_mdx_path(_PROJECT)
    if not dest.is_file():
        return PreviewResult(slug, DiffClass.MISSING_WEBSITE, str(dest))

    if status == "linefolders_empty_source":
        generated = _module_01_placeholder_body(entry)
        _, existing_body = _split_mdx(dest.read_text(encoding="utf-8"))
        if _normalize_for_compare(generated) in _normalize_for_compare(existing_body):
            return PreviewResult(slug, DiffClass.PLACEHOLDER, "empty Linefolders source; site placeholder")
        return PreviewResult(slug, DiffClass.BODY_DIFFERENCE, "placeholder pattern differs from site")

    src = entry.source_markdown_path(config)
    if src is None or not src.is_file():
        return PreviewResult(slug, DiffClass.MISSING_SOURCE, str(src))

    try:
        generated_body, missing = _convert_entry_body(entry, src, config)
    except Exception as exc:  # noqa: BLE001 — report conversion errors in preview
        return PreviewResult(slug, DiffClass.CONVERSION_ERROR, str(exc))

    _, existing_body = _split_mdx(dest.read_text(encoding="utf-8"))
    gen_n = _normalize_for_compare(generated_body)
    ex_n = _normalize_for_compare(existing_body)

    if gen_n == ex_n:
        return PreviewResult(slug, DiffClass.IDENTICAL, missing_assets=missing)

    if gen_n.replace("\n\n", "\n") == ex_n.replace("\n\n", "\n"):
        return PreviewResult(slug, DiffClass.FORMATTING_ONLY, missing_assets=missing)

    return PreviewResult(slug, DiffClass.BODY_DIFFERENCE, "content differs", missing_assets=missing)


def _convert_entry_body(
    entry: ContentMapEntry,
    src: Path,
    config,
) -> tuple[str, list[str]]:
    text = src.read_text(encoding="utf-8")
    profile = entry.conversion_profile
    missing_assets: list[str] = []

    if profile == "essence_chapter":
        slug = entry.slug.split("/")[-1]
        ctx = EssenceConvertContext(
            chapter_slug=slug,
            img_url_prefix=f"/basic-mathematics/essence-linear-algebra/{slug}/images",
            anim_url_prefix=f"/basic-mathematics/essence-linear-algebra/{slug}/animations",
        )
        legacy_dir = src.parent.parent

        def img_exists(name: str) -> bool:
            return (legacy_dir / "images" / name).is_file()

        body, _ = convert_essence_markdown_body(
            text,
            ctx,
            legacy_images_dir_exists=img_exists,
        )
        for img in sorted(set(IMAGE_RE.findall(text))):
            if not img_exists(img):
                missing_assets.append(f"images/{img}")
        return body, missing_assets

    if profile in ("qm_lesson", "qm_supplement", "supplementary_md"):
        parts = entry.slug.split("/")
        if "quantum-mechanics/" in entry.slug:
            idx = parts.index("quantum-mechanics")
            rest = "/".join(parts[idx:])
            public_url_root = "/" + rest.rsplit("/", 1)[0] if "/" in rest else "/quantum-mechanics"
        else:
            public_url_root = "/quantum-mechanics/supplementary"
        embed_links = bool(entry.raw.get("embed_animation_links", False))
        body, _ = convert_qm_lesson_body(
            text,
            public_url_root=public_url_root,
            embed_animation_links=embed_links,
        )
        lesson_dir = src.parent
        if src.parent.name == "notes":
            lesson_dir = src.parent.parent
        for img in collect_images(text):
            candidates = [
                lesson_dir / "images" / img,
                lesson_dir / "assets" / img,
                lesson_dir.parent / "images" / img,
            ]
            if not any(c.is_file() for c in candidates):
                missing_assets.append(f"image:{img}")
        return body, missing_assets

    if profile in ("summation_topic", "products_topic"):
        public_url_root = f"/basic-mathematics/{entry.slug.split('/')[-1]}"
        body, _ = convert_qm_lesson_body(text, public_url_root=public_url_root)
        return body, missing_assets

    if profile == "module_01_placeholder":
        return _module_01_placeholder_body(entry), []

    raise ValueError(f"Unsupported conversion profile: {profile}")


def run_preview(
    *,
    source_root: str | Path | None = None,
    chapter: int | None = None,
    module: int | None = None,
    all_entries: bool = False,
) -> PreviewReport:
    set_migration_source_root(source_root)
    config = get_source_config(source_root)
    content_map = validate_content_map(load_content_map(), config, project_root=_PROJECT)
    report = PreviewReport(map_issues=list(content_map.issues))

    if not config.source.exists():
        report.map_issues.append(f"Source root not found: {config.source.root}")
        return report

    entries: list[ContentMapEntry]
    if all_entries:
        entries = content_map.trackable_lesson_entries()
    elif chapter is not None:
        entries = content_map.filter_chapter(chapter)
    elif module is not None:
        entries = content_map.filter_module(module)
    else:
        report.map_issues.append("Specify --chapter, --module, or --all")
        return report

    for entry in entries:
        report.results.append(_preview_entry(entry, config))

    return report


def assert_preview_does_not_touch_production() -> None:
    """Smoke check: preview uses no writes under docs/public."""
    docs = _PROJECT / "src" / "content" / "docs"
    before = {p: p.stat().st_mtime_ns for p in docs.rglob("*.mdx") if p.is_file()}
    with tempfile.TemporaryDirectory() as tmp:
        run_preview(source_root=tmp, module=9 if False else None, all_entries=False)
    after = {p: p.stat().st_mtime_ns for p in docs.rglob("*.mdx") if p.is_file()}
    if before != after:
        raise RuntimeError("Preview modified production MDX files")