"""
Resolve Linefolders module/chapter directories and lesson Markdown files.

This module only resolves source paths. It does not map to website slugs or MDX.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from content_sync.config import ContentArea, ContentSourceConfig, get_source_config

# Leading module folder: "01 PreCourse...", "09 Quantum Search + Estimation"
_MODULE_PREFIX_RE = re.compile(r"^(\d+)\s")

# Essence chapter folders: "01-Vectors", "16-Abstract Vector Spaces"
_CHAPTER_PREFIX_RE = re.compile(r"^(\d{1,2})-", re.IGNORECASE)

# Canonical primary lesson note basenames (case-insensitive match).
_CANONICAL_PRIMARY_NAMES = frozenset(
    {
        "notes.md",
        "lecture-notes.md",
        "lecture_notes.md",
    }
)

# Alternate canonical spelling observed in ClassNotes.
_CANONICAL_PRIMARY_EXACT = frozenset({"Lecture_Notes.md"})

_TRANSCRIPT_MARKERS = (
    "transcript",
    "transcription",
    "chatgpt",
    "corrected transcript",
    "corrected transcription",
)

_DEV_DOC_NAMES = frozenset(
    {
        "readme.md",
        "changelog.md",
        "license.md",
        "security.md",
        "authors.md",
        "roadmap.md",
        "image-mapping.md",
    }
)


class MarkdownRole(str, Enum):
    PRIMARY_CANDIDATE = "primary_candidate"
    ADDITIONAL_EDUCATIONAL = "additional_educational"
    PRACTICE = "practice"
    SOLUTIONS = "solutions"
    QUICK_REVISION = "quick_revision"
    STUDY_NOTES = "study_notes"
    README = "readme"
    DEVELOPMENT_DOC = "development_doc"
    SOURCE_TRANSCRIPT = "source_transcript"
    INDEX = "index"
    EXCLUDED = "excluded"


@dataclass(frozen=True)
class ClassifiedMarkdown:
    path: Path
    relative_to_lesson: str
    role: MarkdownRole
    reason: str


@dataclass
class LessonMarkdownScan:
    lesson_dir: Path
    by_role: dict[MarkdownRole, list[ClassifiedMarkdown]] = field(default_factory=dict)
    primary_candidates: list[ClassifiedMarkdown] = field(default_factory=list)
    ambiguous_primary: bool = False
    primary_resolved: Path | None = None

    def add(self, item: ClassifiedMarkdown) -> None:
        self.by_role.setdefault(item.role, []).append(item)
        if item.role == MarkdownRole.PRIMARY_CANDIDATE:
            self.primary_candidates.append(item)

    def finalize_primary(self) -> None:
        if len(self.primary_candidates) == 1:
            self.primary_resolved = self.primary_candidates[0].path
            self.ambiguous_primary = False
        elif len(self.primary_candidates) > 1:
            self.primary_resolved = None
            self.ambiguous_primary = True
        else:
            self.primary_resolved = None
            self.ambiguous_primary = False


@dataclass(frozen=True)
class ModuleResolution:
    module_number: int
    directories: tuple[Path, ...]
    ambiguous: bool
    is_empty: bool

    @property
    def directory(self) -> Path | None:
        if self.ambiguous or not self.directories:
            return None
        return self.directories[0]


@dataclass
class ModuleScan:
    by_number: dict[int, list[Path]] = field(default_factory=dict)

    def add(self, path: Path, number: int) -> None:
        self.by_number.setdefault(number, []).append(path)


@dataclass(frozen=True)
class ChapterResolution:
    chapter_number: int
    directories: tuple[Path, ...]
    ambiguous: bool

    @property
    def directory(self) -> Path | None:
        if self.ambiguous or not self.directories:
            return None
        return self.directories[0]


@dataclass
class ChapterScan:
    by_number: dict[int, list[Path]] = field(default_factory=dict)

    def add(self, path: Path, number: int) -> None:
        self.by_number.setdefault(number, []).append(path)


def _basename_key(name: str) -> str:
    return name.casefold()


def _is_under(relative: Path, parent_name: str) -> bool:
    parts = relative.parts
    return parent_name in parts


def classify_markdown(path: Path, lesson_dir: Path) -> ClassifiedMarkdown:
    """Classify a single Markdown file within a lesson directory tree."""
    try:
        rel = path.relative_to(lesson_dir)
    except ValueError:
        rel = Path(path.name)
    rel_str = rel.as_posix()
    name = path.name
    lower = _basename_key(name)
    parent_parts = rel.parts

    if lower == "readme.md" or lower.endswith(".readme.md"):
        return ClassifiedMarkdown(path, rel_str, MarkdownRole.README, "README file")

    if lower in _DEV_DOC_NAMES:
        return ClassifiedMarkdown(
            path, rel_str, MarkdownRole.DEVELOPMENT_DOC, "Development or meta documentation"
        )

    if lower in ("index.md", "00_index.md") or name == "00_Index.md":
        return ClassifiedMarkdown(path, rel_str, MarkdownRole.INDEX, "Index or table of contents")

    lowered_full = rel_str.casefold()
    if any(marker in lowered_full for marker in _TRANSCRIPT_MARKERS):
        return ClassifiedMarkdown(
            path, rel_str, MarkdownRole.SOURCE_TRANSCRIPT, "Source transcript or reference capture"
        )

    if _is_under(rel, "practice"):
        if lower == "solutions.md":
            return ClassifiedMarkdown(path, rel_str, MarkdownRole.SOLUTIONS, "Solutions")
        if lower in ("quick-revision.md", "quick_revision.md"):
            return ClassifiedMarkdown(
                path, rel_str, MarkdownRole.QUICK_REVISION, "Quick revision notes"
            )
        if lower == "practice_questions.md":
            return ClassifiedMarkdown(
                path, rel_str, MarkdownRole.PRACTICE, "Practice questions"
            )
        if lower.endswith(".md"):
            return ClassifiedMarkdown(
                path,
                rel_str,
                MarkdownRole.ADDITIONAL_EDUCATIONAL,
                "Markdown under practice/",
            )

    if lower == "solutions.md":
        return ClassifiedMarkdown(path, rel_str, MarkdownRole.SOLUTIONS, "Solutions")

    if lower == "practice_questions.md":
        return ClassifiedMarkdown(path, rel_str, MarkdownRole.PRACTICE, "Practice questions")

    if lower in ("quick-revision.md",) or name == "Quick_Revision.md":
        return ClassifiedMarkdown(
            path, rel_str, MarkdownRole.QUICK_REVISION, "Quick revision notes"
        )

    if name == "Study_Notes.md" or lower == "study_notes.md":
        return ClassifiedMarkdown(path, rel_str, MarkdownRole.STUDY_NOTES, "Study notes")

    # Canonical primary locations (lesson root or notes/ only).
    if parent_parts[0] == "notes" and len(parent_parts) == 2:
        sub_name = parent_parts[1]
        sub_lower = _basename_key(sub_name)
        if sub_lower in _CANONICAL_PRIMARY_NAMES or sub_name in _CANONICAL_PRIMARY_EXACT:
            return ClassifiedMarkdown(
                path, rel_str, MarkdownRole.PRIMARY_CANDIDATE, "Canonical nested lesson notes"
            )
        if sub_lower.endswith(".md") and sub_lower not in _DEV_DOC_NAMES:
            return ClassifiedMarkdown(
                path,
                rel_str,
                MarkdownRole.ADDITIONAL_EDUCATIONAL,
                "Nested educational Markdown in notes/",
            )

    if len(parent_parts) == 1:
        if lower in _CANONICAL_PRIMARY_NAMES or name in _CANONICAL_PRIMARY_EXACT:
            return ClassifiedMarkdown(
                path, rel_str, MarkdownRole.PRIMARY_CANDIDATE, "Canonical lesson root notes"
            )
        if _looks_like_primary_notes_heuristic(name):
            return ClassifiedMarkdown(
                path,
                rel_str,
                MarkdownRole.PRIMARY_CANDIDATE,
                "Heuristic primary (educational Notes markdown at lesson root)",
            )
        if lower.endswith(".md"):
            return ClassifiedMarkdown(
                path,
                rel_str,
                MarkdownRole.ADDITIONAL_EDUCATIONAL,
                "Educational Markdown at lesson root",
            )

    if lower.endswith(".md"):
        return ClassifiedMarkdown(
            path, rel_str, MarkdownRole.EXCLUDED, "Markdown outside lesson root/notes scope"
        )

    return ClassifiedMarkdown(path, rel_str, MarkdownRole.EXCLUDED, "Not a Markdown file")


def _looks_like_primary_notes_heuristic(filename: str) -> bool:
    """True for names like '01 QC Foundations Part A Notes.md' (not transcripts)."""
    lower = filename.casefold()
    if not lower.endswith(".md"):
        return False
    if any(marker in lower for marker in _TRANSCRIPT_MARKERS):
        return False
    if lower in _DEV_DOC_NAMES or lower == "readme.md":
        return False
    if lower.endswith(" notes.md"):
        return True
    # Standalone topic file at lesson root (e.g. 03 QC Foundations.md).
    if re.match(r"^\d{2}\s.+\.md$", filename, re.IGNORECASE):
        return True
    return False


def _iter_lesson_markdown_files(lesson_dir: Path) -> list[Path]:
    """Collect Markdown at lesson root and under notes/ (one level), and practice/."""
    if not lesson_dir.is_dir():
        return []
    found: list[Path] = []
    for child in lesson_dir.iterdir():
        if child.is_file() and child.suffix.lower() == ".md":
            found.append(child)
        elif child.is_dir() and child.name in ("notes", "practice"):
            for sub in child.iterdir():
                if sub.is_file() and sub.suffix.lower() == ".md":
                    found.append(sub)
    return sorted(found)


def scan_lesson_markdown(lesson_dir: Path) -> LessonMarkdownScan:
    scan = LessonMarkdownScan(lesson_dir=lesson_dir.resolve())
    for md in _iter_lesson_markdown_files(scan.lesson_dir):
        scan.add(classify_markdown(md, scan.lesson_dir))
    scan.finalize_primary()
    return scan


def _parse_module_number(dir_name: str) -> int | None:
    m = _MODULE_PREFIX_RE.match(dir_name)
    if not m:
        return None
    return int(m.group(1))


def scan_modules(config: ContentSourceConfig) -> ModuleScan:
    scan = ModuleScan()
    class_notes = config.area_path(ContentArea.CLASS_NOTES)
    if not class_notes.exists():
        return scan
    for child in sorted(class_notes.absolute.iterdir()):
        if not child.is_dir():
            continue
        num = _parse_module_number(child.name)
        if num is None:
            continue
        scan.add(child, num)
    return scan


def resolve_module(
    module_number: int,
    config: ContentSourceConfig | None = None,
    *,
    explicit_source_root: Path | str | None = None,
) -> ModuleResolution:
    if config is None:
        config = get_source_config(explicit_source_root)
    scanned = scan_modules(config)
    paths = scanned.by_number.get(module_number, [])
    paths_sorted = tuple(sorted(paths, key=lambda p: p.name))
    ambiguous = len(paths_sorted) > 1
    empty = False
    if len(paths_sorted) == 1:
        empty = _directory_is_effectively_empty(paths_sorted[0])
    return ModuleResolution(
        module_number=module_number,
        directories=paths_sorted,
        ambiguous=ambiguous,
        is_empty=empty,
    )


def _directory_is_effectively_empty(path: Path) -> bool:
    """True when the directory contains no regular files (ignoring editor/VCS junk names)."""
    if not path.is_dir():
        return True
    ignore_names = {".git", ".vscode", ".crossnote", "Thumbs.db", ".DS_Store"}
    for item in path.rglob("*"):
        if not item.is_file():
            continue
        if item.name in ignore_names:
            continue
        return False
    return True


def _parse_chapter_number(dir_name: str) -> int | None:
    m = _CHAPTER_PREFIX_RE.match(dir_name)
    if not m:
        return None
    return int(m.group(1))


def scan_chapters(config: ContentSourceConfig) -> ChapterScan:
    scan = ChapterScan()
    ela = config.area_path(ContentArea.ESSENCE_LINEAR_ALGEBRA)
    if not ela.exists():
        return scan
    for child in sorted(ela.absolute.iterdir()):
        if not child.is_dir():
            continue
        num = _parse_chapter_number(child.name)
        if num is None:
            continue
        scan.add(child, num)
    return scan


def resolve_chapter(
    chapter_number: int,
    config: ContentSourceConfig | None = None,
    *,
    explicit_source_root: Path | str | None = None,
) -> ChapterResolution:
    if config is None:
        config = get_source_config(explicit_source_root)
    scanned = scan_chapters(config)
    paths = scanned.by_number.get(chapter_number, [])
    paths_sorted = tuple(sorted(paths, key=lambda p: p.name))
    ambiguous = len(paths_sorted) > 1
    return ChapterResolution(
        chapter_number=chapter_number,
        directories=paths_sorted,
        ambiguous=ambiguous,
    )