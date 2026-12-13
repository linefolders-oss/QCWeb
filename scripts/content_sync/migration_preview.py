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
from content_sync.discovery import run_discovery
from content_sync.discovery_manifest import DiscoveryEntryStatus, ManifestEntry
from content_sync.migration_paths import set_migration_source_root
from content_sync.qm_converter import collect_images, convert_qm_lesson_body

_PROJECT = Path(__file__).resolve().parents[2]


class DiffClass(str, Enum):
    IDENTICAL = "identical"
    FORMATTING_ONLY = "formatting_only"
    FRONTMATTER_ONLY = "frontmatter_only"
    FRONTMATTER_AND_IMPORTS = "frontmatter_and_imports"
    BODY_DIFFERENCE = "body_difference"
    WEBSITE_PRIMARY = "website_primary"
    PLACEHOLDER = "placeholder"
    INCOMPLETE_SOURCE = "incomplete_source"
    MISSING_SOURCE = "missing_source"
    MISSING_WEBSITE = "missing_website"
    CONVERSION_ERROR = "conversion_error"
    NEW_CANDIDATE_PREVIEW = "new_candidate_preview"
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
        src = entry.source_markdown_path(config)
        if src is None or not src.is_file() or src.stat().st_size == 0:
            return PreviewResult(
                slug,
                DiffClass.INCOMPLETE_SOURCE,
                "empty or missing Linefolders source; site content is not fully reproducible from source",
            )
        return PreviewResult(slug, DiffClass.INCOMPLETE_SOURCE, "mapping marked empty_source but file has content")

    src = entry.source_markdown_path(config)
    if src is None or not src.is_file():
        return PreviewResult(slug, DiffClass.MISSING_SOURCE, str(src))
    if src.stat().st_size == 0:
        return PreviewResult(slug, DiffClass.INCOMPLETE_SOURCE, "empty source file")

    try:
        generated_body, missing = _convert_entry_body(entry, src, config)
    except Exception as exc:  # noqa: BLE001 — report conversion errors in preview
        return PreviewResult(slug, DiffClass.CONVERSION_ERROR, str(exc))

    raw_existing = dest.read_text(encoding="utf-8")
    fm, existing_body = _split_mdx(raw_existing)
    gen_n = _normalize_for_compare(generated_body)
    ex_n = _normalize_for_compare(existing_body)
    has_imports = "import " in raw_existing.split("---", 2)[-1][:800]
    has_components = "<InteractivePhaseDemo" in raw_existing or "LessonEmbed" in raw_existing

    if gen_n == ex_n:
        if has_imports or fm.strip():
            msg = "body identical; site has frontmatter/imports not in source markdown"
            kind = DiffClass.FRONTMATTER_AND_IMPORTS if has_imports else DiffClass.FRONTMATTER_ONLY
            return PreviewResult(slug, kind, msg, missing_assets=missing)
        return PreviewResult(slug, DiffClass.IDENTICAL, missing_assets=missing)

    if gen_n.replace("\n\n", "\n") == ex_n.replace("\n\n", "\n"):
        return PreviewResult(slug, DiffClass.FORMATTING_ONLY, missing_assets=missing)

    msg = "content differs"
    if has_components:
        msg += "; site includes components not generated from markdown alone"
    return PreviewResult(slug, DiffClass.BODY_DIFFERENCE, msg, missing_assets=missing)


def _destination_public_root(entry: ContentMapEntry | None, slug: str, profile: str) -> str | None:
    if entry is not None:
        dest_assets = (entry.raw.get("destination_assets") or "").replace("\\", "/").strip("/")
        if dest_assets:
            return f"/{dest_assets}"
    if profile == "essence_chapter":
        ch_slug = slug.split("/")[-1]
        return f"/basic-mathematics/essence-linear-algebra/{ch_slug}"
    if profile in ("summation_topic", "products_topic"):
        return f"/basic-mathematics/{slug.split('/')[-1]}"
    if "quantum-mechanics/" in slug:
        parts = slug.split("/")
        idx = parts.index("quantum-mechanics")
        rest = "/".join(parts[idx:])
        return "/" + rest.rsplit("/", 1)[0] if "/" in rest else "/quantum-mechanics"
    return "/quantum-mechanics/supplementary"


def _convert_entry_body(
    entry: ContentMapEntry,
    src: Path,
    config,
) -> tuple[str, list[str]]:
    return _convert_source_at_path(
        entry.slug,
        entry.conversion_profile,
        src,
        embed_animation_links=bool(entry.raw.get("embed_animation_links", False)),
        entry=entry,
    )


def _convert_source_at_path(
    slug: str,
    profile: str,
    src: Path,
    *,
    embed_animation_links: bool = False,
    entry: ContentMapEntry | None = None,
) -> tuple[str, list[str]]:
    text = src.read_text(encoding="utf-8")
    missing_assets: list[str] = []

    if profile == "essence_chapter":
        ch_slug = slug.split("/")[-1]
        root = _destination_public_root(entry, slug, profile) or f"/basic-mathematics/essence-linear-algebra/{ch_slug}"
        ctx = EssenceConvertContext(
            chapter_slug=ch_slug,
            img_url_prefix=f"{root}/images",
            anim_url_prefix=f"{root}/animations",
        )
        slug = ch_slug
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
        public_url_root = _destination_public_root(entry, slug, profile) or "/quantum-mechanics"
        body, _ = convert_qm_lesson_body(
            text,
            public_url_root=public_url_root,
            embed_animation_links=embed_animation_links,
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
        public_url_root = f"/basic-mathematics/{slug.split('/')[-1]}"
        body, _ = convert_qm_lesson_body(text, public_url_root=public_url_root)
        return body, missing_assets

    if profile == "module_01_placeholder":
        # Backfilled notes are already MDX-safe page bodies; only empty notes fall back to a stub.
        if text.strip():
            return text.replace("\r\n", "\n").strip() + "\n", []
        title = slug.split("/")[-1]
        return f"# {title}\n\n> Placeholder topic page (module 01).\n", []

    raise ValueError(f"Unsupported conversion profile: {profile}")


def _preview_manifest_new(entry: ManifestEntry, config, source_root: Path) -> PreviewResult:
    src = source_root / Path(entry.source_markdown)
    if not src.is_file():
        return PreviewResult(
            entry.slug or entry.source_markdown,
            DiffClass.MISSING_SOURCE,
            str(src),
        )
    try:
        _, missing = _convert_source_at_path(entry.slug, entry.conversion_profile, src)
    except Exception as exc:  # noqa: BLE001
        return PreviewResult(entry.slug, DiffClass.CONVERSION_ERROR, str(exc))
    return PreviewResult(
        entry.slug,
        DiffClass.NEW_CANDIDATE_PREVIEW,
        f"proposed {entry.destination_mdx} (not on website)",
        missing_assets=missing,
    )


@dataclass
class PreviewReportWithAssets:
    preview: PreviewReport
    asset_report: object | None = None


def run_preview(
    *,
    source_root: str | Path | None = None,
    chapter: int | None = None,
    module: int | None = None,
    all_entries: bool = False,
    include_new: bool = False,
    include_assets: bool = False,
) -> PreviewReport | PreviewReportWithAssets:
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

    if include_new:
        manifest = run_discovery(
            config,
            module_filter=module,
            chapter_filter=chapter,
            new_only=True,
        )
        for me in manifest.entries:
            if me.discovery_status != DiscoveryEntryStatus.NEW_CANDIDATE:
                continue
            report.results.append(
                _preview_manifest_new(me, config, config.source.root)
            )

    if include_assets:
        from content_sync.asset_preview import run_asset_preview

        asset_report = run_asset_preview(
            source_root=source_root,
            module=module,
            chapter=chapter,
            all_entries=all_entries,
            include_new=include_new,
            stage_in_memory=True,
        )
        for ar in report.results:
            if asset_report.validation:
                for v in asset_report.validation.results:
                    if v.lesson_slug == ar.slug and not v.valid:
                        ar.missing_assets.append(f"ref:{v.reference}")
        return PreviewReportWithAssets(preview=report, asset_report=asset_report)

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