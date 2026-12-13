"""Validate asset references in generated preview MDX and staged assets."""

from __future__ import annotations

import re
from pathlib import Path

from dataclasses import dataclass

from content_sync.asset_manifest import AssetComparisonStatus, AssetManifest

LESSON_EMBED_SRC_RE = re.compile(r'<LessonEmbed[^>]+src="(/[^"?]+)')
MARKDOWN_IMG_RE = re.compile(r"!\[[^\]]*\]\((/[^)]+)\)")
WORKSPACE_PATH_RE = re.compile(
    r"(?:QuantumMechanics-Linefolders|MyLearningNotes|Obsidian|"
    r"[A-Za-z]:\\(?:Users|Personal|Program Files|Windows)(?:\\|$))",
    re.IGNORECASE,
)


@dataclass
class ReferenceValidation:
    lesson_slug: str
    reference: str
    valid: bool
    reason: str = ""
    uses_production_file: bool = False


@dataclass
class ValidationReport:
    results: list[ReferenceValidation]
    publication_ready: bool

    @property
    def valid_count(self) -> int:
        return sum(1 for r in self.results if r.valid)

    @property
    def invalid_count(self) -> int:
        return sum(1 for r in self.results if not r.valid)


def _public_path_exists(
    url_path: str,
    staged_public: Path | None,
    production_public: Path,
) -> tuple[bool, bool]:
    """Return (exists, is_production_only)."""
    rel = url_path.lstrip("/")
    staged_ok = staged_public and (staged_public / rel).is_file()
    prod_ok = (production_public / rel).is_file()
    if staged_ok:
        return True, False
    if prod_ok:
        return True, True
    return False, False


def extract_embed_refs(mdx_body: str) -> list[str]:
    return LESSON_EMBED_SRC_RE.findall(mdx_body)


def extract_markdown_image_refs(mdx_body: str) -> list[str]:
    return [m for m in MARKDOWN_IMG_RE.findall(mdx_body) if m.startswith("/")]


def validate_generated_mdx(
    lesson_slug: str,
    mdx_body: str,
    manifest: AssetManifest,
    *,
    staged_public: Path | None,
    production_public: Path,
) -> list[ReferenceValidation]:
    planned_dest = {e.destination: e for e in manifest.entries}
    planned_urls = {f"/{d}" for d in planned_dest}
    results: list[ReferenceValidation] = []

    for ref in extract_embed_refs(mdx_body) + extract_markdown_image_refs(mdx_body):
        rel = ref.lstrip("/")
        if ".." in rel:
            results.append(
                ReferenceValidation(lesson_slug, ref, False, "path_traversal")
            )
            continue
        if rel in planned_dest or ref in planned_urls:
            results.append(ReferenceValidation(lesson_slug, ref, True, "planned_asset"))
            continue
        exists, prod_only = _public_path_exists(ref, staged_public, production_public)
        if exists:
            results.append(
                ReferenceValidation(
                    lesson_slug,
                    ref,
                    True,
                    "production_asset" if prod_only else "staged_asset",
                    uses_production_file=prod_only,
                )
            )
        else:
            results.append(
                ReferenceValidation(lesson_slug, ref, False, "missing_asset")
            )

    if WORKSPACE_PATH_RE.search(mdx_body):
        results.append(
            ReferenceValidation(
                lesson_slug,
                "(workspace path in body)",
                False,
                "workspace_absolute_path",
            )
        )

    return results


def validate_manifest_entries(manifest: AssetManifest) -> None:
    for entry in manifest.entries:
        if entry.conflicts:
            entry.validation_status = "conflict"
        elif any("missing_dependency" in w for w in entry.warnings):
            entry.validation_status = "missing_dependencies"
        elif entry.comparison_status == AssetComparisonStatus.CONFLICT:
            entry.validation_status = "conflict"
        else:
            entry.validation_status = "ok"


def manifest_publication_ready(manifest: AssetManifest, validations: list[ReferenceValidation]) -> bool:
    if manifest.global_conflicts:
        return False
    if manifest.summary.destination_conflicts:
        return False
    if any(not r.valid for r in validations):
        return False
    if any(e.validation_status == "conflict" for e in manifest.entries):
        return False
    return True