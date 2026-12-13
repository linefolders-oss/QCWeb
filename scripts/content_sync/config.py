"""
Central content source root and content-area path configuration.

Precedence for source root:
  1. Explicit ``source_root`` argument
  2. ``QM_CONTENT_SOURCE_ROOT`` environment variable
  3. ``DEFAULT_SOURCE_ROOT``
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Mapping

ENV_SOURCE_ROOT = "QM_CONTENT_SOURCE_ROOT"

DEFAULT_SOURCE_ROOT = Path(
    r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics"
)


class ContentArea(str, Enum):
    BASIC_MATHEMATICS = "basic_mathematics"
    ESSENCE_LINEAR_ALGEBRA = "essence_linear_algebra"
    SUMMATION = "summation"
    PRODUCTS = "products"
    CLASS_NOTES = "class_notes"
    SUPPLEMENTARY_NOTES = "supplementary_notes"
    SHARED_EMBED = "shared_embed"


_AREA_RELATIVE: Mapping[ContentArea, str] = {
    ContentArea.BASIC_MATHEMATICS: "BasicMaths",
    ContentArea.ESSENCE_LINEAR_ALGEBRA: "BasicMaths/Essence of linear algebra",
    ContentArea.SUMMATION: "BasicMaths/Summation",
    ContentArea.PRODUCTS: "BasicMaths/Products",
    ContentArea.CLASS_NOTES: "ClassNotes",
    ContentArea.SUPPLEMENTARY_NOTES: "MyNotes",
    ContentArea.SHARED_EMBED: "embed",
}


def area_relative_path(area: ContentArea) -> str:
    return _AREA_RELATIVE[area]


class SourceNotAvailableError(FileNotFoundError):
    """Raised when a source-dependent operation requires a missing directory."""

    def __init__(self, path: Path, message: str | None = None) -> None:
        self.path = path
        super().__init__(message or f"Content source path does not exist: {path}")


@dataclass(frozen=True)
class SourceRootConfig:
    """Resolved source root (absolute path). Existence is not validated here."""

    root: Path

    @staticmethod
    def resolve(
        explicit_source_root: Path | str | None = None,
    ) -> SourceRootConfig:
        if explicit_source_root is not None:
            raw = _normalize_path_input(explicit_source_root)
        else:
            env_val = os.environ.get(ENV_SOURCE_ROOT)
            if env_val is not None and env_val.strip():
                raw = _normalize_path_input(env_val.strip())
            else:
                raw = DEFAULT_SOURCE_ROOT
        return SourceRootConfig(root=raw.resolve())

    def exists(self) -> bool:
        return self.root.is_dir()


def _normalize_path_input(value: Path | str) -> Path:
    """Expand user and normalize slashes; relative paths resolve against cwd."""
    p = Path(value).expanduser()
    if not p.is_absolute():
        p = Path.cwd() / p
    return p


@dataclass(frozen=True)
class ContentAreaPath:
    area: ContentArea
    relative: str
    absolute: Path

    def exists(self) -> bool:
        return self.absolute.is_dir()

    def missing_message(self) -> str:
        return (
            f"Expected content area '{self.area.value}' at "
            f"{self.absolute} (relative to source root: {self.relative})"
        )


@dataclass(frozen=True)
class ContentSourceConfig:
    source: SourceRootConfig

    def area_path(self, area: ContentArea) -> ContentAreaPath:
        rel = area_relative_path(area)
        return ContentAreaPath(
            area=area,
            relative=rel,
            absolute=self.source.root / Path(rel),
        )

    def all_areas(self) -> list[ContentAreaPath]:
        return [self.area_path(a) for a in ContentArea]

    def require_source_root(self) -> None:
        if not self.source.exists():
            raise SourceNotAvailableError(self.source.root)

    def require_area(self, area: ContentArea) -> ContentAreaPath:
        self.require_source_root()
        ap = self.area_path(area)
        if not ap.exists():
            raise SourceNotAvailableError(
                ap.absolute,
                ap.missing_message(),
            )
        return ap


def get_source_config(
    explicit_source_root: Path | str | None = None,
) -> ContentSourceConfig:
    return ContentSourceConfig(source=SourceRootConfig.resolve(explicit_source_root))