#!/usr/bin/env python3
"""Regenerate existing_content_map.json from canonical lesson tables (dev utility)."""

from __future__ import annotations

import json
from pathlib import Path

MAP_PATH = Path(__file__).with_name("existing_content_map.json")

ESSENCE_CHAPTERS: list[tuple[str, int, str, int]] = [
    ("01-Vectors", 1, "01-vectors", 2),
    ("02-Linear Combinations, Span, And Basis Vectors", 2, "02-linear-combinations-span-and-basis-vectors", 3),
    ("03-Linear Transformations And Matrices", 3, "03-linear-transformations-and-matrices", 4),
    ("04-Matrix Multiplication As Composition", 4, "04-matrix-multiplication-as-composition", 5),
    ("05-Three-Dimensional Linear Transformations", 5, "05-three-dimensional-linear-transformations", 6),
    ("06-The Determinant", 6, "06-the-determinant", 7),
    ("07-Inverse Matrices, Column Space And Null Space", 7, "07-inverse-matrices-column-space-and-null-space", 8),
    ("08-Nonsquare Matrices As Transformations Between Dimensions", 8, "08-nonsquare-matrices-as-transformations-between-dimensions", 9),
    ("09-Dot Products And Duality", 9, "09-dot-products-and-duality", 10),
    ("10-Cross Products", 10, "10-cross-products", 11),
    ("11-Cross Products In The Light Of Linear Transformations", 11, "11-cross-products-in-the-light-of-linear-transformations", 12),
    ("12-Cramer's Rule, Explained Geometrically", 12, "12-cramers-rule-explained-geometrically", 13),
    ("13-Change Of Basis", 13, "13-change-of-basis", 14),
    ("14-Eigenvectors And Eigenvalues", 14, "14-eigenvectors-and-eigenvalues", 15),
    ("15-A Quick Trick For Computing Eigenvalues", 15, "15-a-quick-trick-for-computing-eigenvalues", 16),
    ("16-Abstract Vector Spaces", 16, "16-abstract-vector-spaces", 17),
]

MODULE01_TOPICS: list[tuple[str, str, int]] = [
    ("01-introduction-to-linear-algebra", "01_Introduction_to_Linear_Algebra.md", 2),
    ("02-scalars-and-vectors", "02_Scalars_and_Vectors.md", 3),
    ("03-vector-operations", "03_Vector_Operations.md", 4),
    ("04-matrices", "04_Matrices.md", 5),
    ("05-matrix-operations", "05_Matrix_Operations.md", 6),
    ("06-linear-equations", "06_Linear_Equations.md", 7),
    ("07-important-formulas", "07_Important_Formulas.md", 8),
    ("08-worked-examples", "08_Worked_Examples.md", 9),
    ("09-questions-to-revise", "09_Questions_To_Revise.md", 10),
]


def entry(
    slug: str,
    *,
    area: str,
    role: str,
    conversion_profile: str,
    source_directory: str,
    source_markdown: str,
    destination_mdx: str,
    destination_assets: str,
    mapping_status: str = "linefolders_verified",
    module: int | None = None,
    chapter: int | None = None,
    sidebar_order: int | None = None,
    title: str | None = None,
    extras: dict | None = None,
) -> dict:
    row = {
        "slug": slug,
        "area": area,
        "module": module,
        "chapter": chapter,
        "role": role,
        "conversion_profile": conversion_profile,
        "source_directory": source_directory,
        "source_markdown": source_markdown,
        "destination_mdx": destination_mdx,
        "destination_assets": destination_assets,
        "mapping_status": mapping_status,
    }
    if sidebar_order is not None:
        row["sidebar_order"] = sidebar_order
    if title:
        row["title"] = title
    if extras:
        row.update(extras)
    return row


def build_entries() -> list[dict]:
    out: list[dict] = []

    for folder, ch, slug, order in ESSENCE_CHAPTERS:
        out.append(
            entry(
                f"basic-mathematics/essence-linear-algebra/{slug}",
                area="essence_linear_algebra",
                chapter=ch,
                role="lesson",
                conversion_profile="essence_chapter",
                source_directory=f"BasicMaths/Essence of linear algebra/{folder}",
                source_markdown="notes/lecture-notes.md",
                destination_mdx=f"basic-mathematics/essence-linear-algebra/{slug}.mdx",
                destination_assets=f"basic-mathematics/essence-linear-algebra/{slug}",
                sidebar_order=order,
            )
        )

    out.append(
        entry(
            "basic-mathematics/summation",
            area="summation",
            role="lesson",
            conversion_profile="summation_topic",
            source_directory="BasicMaths/Summation",
            source_markdown="Summation_Basics.md",
            destination_mdx="basic-mathematics/summation.mdx",
            destination_assets="basic-mathematics/summation",
            sidebar_order=18,
        )
    )
    out.append(
        entry(
            "basic-mathematics/products",
            area="products",
            role="lesson",
            conversion_profile="products_topic",
            source_directory="BasicMaths/Products",
            source_markdown="Products.md",
            destination_mdx="basic-mathematics/products.mdx",
            destination_assets="basic-mathematics/products",
            sidebar_order=19,
        )
    )

    m01_base = "ClassNotes/01 PreCourseVideos&Notes"
    for slug, md, order in MODULE01_TOPICS:
        out.append(
            entry(
                f"quantum-mechanics/module-01-pre-course/{slug}",
                area="class_notes",
                module=1,
                role="lesson",
                conversion_profile="module_01_placeholder",
                source_directory=f"{m01_base}/Notes",
                source_markdown=md,
                destination_mdx=f"quantum-mechanics/module-01-pre-course/{slug}.mdx",
                destination_assets="quantum-mechanics/module-01-pre-course",
                mapping_status="linefolders_empty_source",
                sidebar_order=order,
            )
        )

    m02 = "ClassNotes/02 Mathematical Foundations Part A"
    out.extend(
        [
            entry(
                "quantum-mechanics/module-02-mathematical-foundations-part-a/mathematical-foundations-part-a",
                area="class_notes",
                module=2,
                role="lesson",
                conversion_profile="qm_lesson",
                source_directory=m02,
                source_markdown="01 Mathematical Foundations Part A Notes.md",
                destination_mdx="quantum-mechanics/module-02-mathematical-foundations-part-a/mathematical-foundations-part-a.mdx",
                destination_assets="quantum-mechanics/module-02-mathematical-foundations-part-a",
                sidebar_order=2,
            ),
            entry(
                "quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher",
                area="class_notes",
                module=2,
                role="lesson",
                conversion_profile="qm_lesson",
                source_directory=m02,
                source_markdown="02 Linear Algebra Refresher for Quantum Computing Notes.md",
                destination_mdx="quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher.mdx",
                destination_assets="quantum-mechanics/module-02-mathematical-foundations-part-a",
                sidebar_order=3,
            ),
        ]
    )

    m03 = "ClassNotes/03 QC Foundations"
    out.extend(
        [
            entry(
                "quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a",
                area="class_notes",
                module=3,
                role="lesson",
                conversion_profile="qm_lesson",
                source_directory=m03,
                source_markdown="01 QC Foundations Part A Notes.md",
                destination_mdx="quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a.mdx",
                destination_assets="quantum-mechanics/module-03-qc-foundations",
                sidebar_order=2,
            ),
            entry(
                "quantum-mechanics/module-03-qc-foundations/qc-foundations-linear-algebra-package",
                area="class_notes",
                module=3,
                role="lesson",
                conversion_profile="qm_lesson",
                source_directory=f"{m03}/03 QC Foundations",
                source_markdown="03 QC Foundations.md",
                destination_mdx="quantum-mechanics/module-03-qc-foundations/qc-foundations-linear-algebra-package.mdx",
                destination_assets="quantum-mechanics/module-03-qc-foundations/qc-foundations-package",
                sidebar_order=3,
            ),
            entry(
                "quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes",
                area="class_notes",
                module=3,
                role="lesson",
                conversion_profile="qm_lesson",
                source_directory=f"{m03}/Quantum_Notes_Updated_Bloch_Sphere",
                source_markdown="Bloch_Sphere_Beginner_Notes.md",
                destination_mdx="quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes.mdx",
                destination_assets="quantum-mechanics/module-03-qc-foundations/bloch-sphere",
                sidebar_order=4,
            ),
        ]
    )

    m04 = "ClassNotes/04 QC Foundations Continued"
    out.extend(
        [
            entry(
                "quantum-mechanics/module-04-qc-foundations-continued/mathematical-foundations-part-c",
                area="class_notes",
                module=4,
                role="lesson",
                conversion_profile="qm_lesson",
                source_directory=f"{m04}/01 Mathematical Foundations Part C",
                source_markdown="Study_Notes.md",
                destination_mdx="quantum-mechanics/module-04-qc-foundations-continued/mathematical-foundations-part-c.mdx",
                destination_assets="quantum-mechanics/module-04-qc-foundations-continued/assets",
                sidebar_order=2,
            ),
            entry(
                "quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c",
                area="class_notes",
                module=4,
                role="lesson",
                conversion_profile="qm_lesson",
                source_directory=f"{m04}/02 QC Foundations Part C",
                source_markdown="Study_Notes.md",
                destination_mdx="quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c.mdx",
                destination_assets="quantum-mechanics/module-04-qc-foundations-continued/assets",
                sidebar_order=3,
            ),
            entry(
                "quantum-mechanics/module-04-qc-foundations-continued/gates-circuits",
                area="class_notes",
                module=4,
                role="lesson",
                conversion_profile="qm_lesson",
                source_directory=f"{m04}/03 Gates Circuits",
                source_markdown="Study_Notes.md",
                destination_mdx="quantum-mechanics/module-04-qc-foundations-continued/gates-circuits.mdx",
                destination_assets="quantum-mechanics/module-04-qc-foundations-continued/assets",
                sidebar_order=4,
            ),
        ]
    )

    def qm_lessons(
        module: int,
        mod_slug: str,
        mod_folder: str,
        lessons: list[tuple[str, str, str, int, bool, list[tuple[str, str, str, int]]]],
    ) -> None:
        for folder, md, slug, order, embed_links, supps in lessons:
            base = f"ClassNotes/{mod_folder}/{folder}"
            out.append(
                entry(
                    f"quantum-mechanics/{mod_slug}/{slug}",
                    area="class_notes",
                    module=module,
                    role="lesson",
                    conversion_profile="qm_lesson",
                    source_directory=base,
                    source_markdown=md,
                    destination_mdx=f"quantum-mechanics/{mod_slug}/{slug}.mdx",
                    destination_assets=f"quantum-mechanics/{mod_slug}/{slug}",
                    sidebar_order=order,
                    extras={"embed_animation_links": embed_links},
                )
            )
            for s_md, s_slug, s_title, s_order in supps:
                out.append(
                    entry(
                        f"quantum-mechanics/{mod_slug}/{s_slug}",
                        area="class_notes",
                        module=module,
                        role="supplement",
                        conversion_profile="qm_supplement",
                        source_directory=base,
                        source_markdown=s_md,
                        destination_mdx=f"quantum-mechanics/{mod_slug}/{s_slug}.mdx",
                        destination_assets=f"quantum-mechanics/{mod_slug}/{slug}",
                        sidebar_order=s_order,
                        title=s_title,
                    )
                )

    qm_lessons(
        5,
        "module-05-core-algorithms",
        "05 Core Algorithms",
        [
            ("01 Core Algorithms Part A", "notes/lecture-notes.md", "core-algorithms-part-a", 2, True, []),
            ("02 Core Algorithms Part B", "notes/lecture-notes.md", "core-algorithms-part-b", 3, True, []),
            (
                "03 Gates & Circuit Design Part B",
                "Lecture_Notes.md",
                "gates-circuit-design-part-b",
                4,
                True,
                [
                    (
                        "practice/practice_questions.md",
                        "gates-circuit-design-part-b-practice",
                        "Gates & Circuit Design Part B — practice questions",
                        5,
                    ),
                ],
            ),
        ],
    )

    qm_lessons(
        6,
        "module-06-gates-circuits-algorithms",
        "06 Gates, Circuit Design And Core Algorithms",
        [
            (
                "01 Gates & Circuit Design (Part C)",
                "Lecture_Notes.md",
                "gates-circuit-design-part-c",
                2,
                True,
                [
                    (
                        "practice/practice_questions.md",
                        "gates-circuit-design-part-c-practice",
                        "Gates & Circuit Design (Part C) — practice questions",
                        3,
                    ),
                ],
            ),
            (
                "02 Core Algorithms (Part C)",
                "Lecture_Notes.md",
                "core-algorithms-part-c",
                4,
                True,
                [
                    (
                        "practice/practice_questions.md",
                        "core-algorithms-part-c-practice",
                        "Core Algorithms (Part C) — practice questions",
                        5,
                    ),
                ],
            ),
            (
                "03 Core Algorithms (Part C)",
                "Lecture_Notes.md",
                "core-algorithms-part-c-qft",
                6,
                True,
                [
                    (
                        "practice/practice_questions.md",
                        "core-algorithms-part-c-qft-practice",
                        "Core Algorithms (Part C) QFT — practice questions",
                        7,
                    ),
                ],
            ),
        ],
    )

    qm_lessons(
        7,
        "module-07-gates-circuits-algorithms",
        "07 Gates, Circuit Design And Core Algorithms",
        [
            (
                "01 Gates Circuit Design Part D",
                "notes/lecture-notes.md",
                "gates-circuit-design-part-d",
                2,
                False,
                [
                    (
                        "practice/Quick_Revision.md",
                        "gates-circuit-design-part-d-quick-revision",
                        "Gates Circuit Design Part D — quick revision",
                        3,
                    ),
                ],
            ),
            (
                "02 Core Algorithms (Part E)",
                "notes/lecture-notes.md",
                "core-algorithms-part-e",
                4,
                False,
                [
                    (
                        "practice/quick-revision.md",
                        "core-algorithms-part-e-quick-revision",
                        "Core Algorithms (Part E) — quick revision",
                        5,
                    ),
                    (
                        "practice/solutions.md",
                        "core-algorithms-part-e-solutions",
                        "Core Algorithms (Part E) — solutions",
                        6,
                    ),
                ],
            ),
            (
                "03 Core Algorithms Wrap-up Part A",
                "notes/lecture-notes.md",
                "core-algorithms-wrap-up-part-a",
                7,
                False,
                [
                    (
                        "practice/quick-revision.md",
                        "core-algorithms-wrap-up-part-a-quick-revision",
                        "Core Algorithms Wrap-up Part A — quick revision",
                        8,
                    ),
                    (
                        "practice/solutions.md",
                        "core-algorithms-wrap-up-part-a-solutions",
                        "Core Algorithms Wrap-up Part A — solutions",
                        9,
                    ),
                ],
            ),
        ],
    )

    qm_lessons(
        8,
        "module-08-gates-circuits-algorithms",
        "08 Gates, Circuit Design And Core Algorithms",
        [
            ("01 Core Algorithms (Part F)", "notes/lecture-notes.md", "core-algorithms-part-f", 2, True, []),
            (
                "02 Core Algorithms Wrap-up (Part B)",
                "notes/lecture-notes.md",
                "core-algorithms-wrap-up-part-b",
                3,
                True,
                [],
            ),
            (
                "03 Gates & Circuit Design (Part E)",
                "notes/lecture-notes.md",
                "gates-circuit-design-part-e",
                4,
                True,
                [],
            ),
        ],
    )

    supp = [
        entry(
            "quantum-mechanics/supplementary/why-quantum-computing",
            area="supplementary_notes",
            role="lesson",
            conversion_profile="supplementary_md",
            source_directory="MyNotes/MarkdownNotes",
            source_markdown="00-why-quantum-computing.md",
            destination_mdx="quantum-mechanics/supplementary/why-quantum-computing.mdx",
            destination_assets="quantum-mechanics/supplementary/images",
            mapping_status="linefolders_partial",
        ),
        entry(
            "quantum-mechanics/supplementary/glossary",
            area="supplementary_notes",
            role="lesson",
            conversion_profile="supplementary_md",
            source_directory="MyNotes/MarkdownNotes",
            source_markdown="glossary.md",
            destination_mdx="quantum-mechanics/supplementary/glossary.mdx",
            destination_assets="quantum-mechanics/supplementary/images",
            mapping_status="linefolders_verified",
        ),
        entry(
            "quantum-mechanics/supplementary/classical-bits-and-reversibility",
            area="supplementary_notes",
            role="lesson",
            conversion_profile="supplementary_md",
            source_directory="MyNotes/MarkdownNotes/02-quantum-computing-foundations",
            source_markdown="01-classical-bits-and-reversibility.md",
            destination_mdx="quantum-mechanics/supplementary/classical-bits-and-reversibility.mdx",
            destination_assets="quantum-mechanics/supplementary/images",
            mapping_status="linefolders_verified",
        ),
        entry(
            "quantum-mechanics/supplementary/gate-geometry-on-the-unit-circle",
            area="supplementary_notes",
            role="lesson",
            conversion_profile="website_primary",
            source_directory="MyNotes/MarkdownNotes",
            source_markdown="",
            destination_mdx="quantum-mechanics/supplementary/gate-geometry-on-the-unit-circle.mdx",
            destination_assets="quantum-mechanics/supplementary/images",
            mapping_status="website_primary",
        ),
        entry(
            "quantum-mechanics/supplementary/chaining-x-and-h-gates",
            area="supplementary_notes",
            role="lesson",
            conversion_profile="supplementary_md",
            source_directory="MyNotes/MarkdownNotes/02-quantum-computing-foundations",
            source_markdown="07-combining-x-and-h.md",
            destination_mdx="quantum-mechanics/supplementary/chaining-x-and-h-gates.mdx",
            destination_assets="quantum-mechanics/supplementary/images",
            mapping_status="linefolders_partial",
        ),
        entry(
            "quantum-mechanics/supplementary/using-interactive-lessons",
            area="supplementary_notes",
            role="lesson",
            conversion_profile="website_primary",
            source_directory="",
            source_markdown="",
            destination_mdx="quantum-mechanics/supplementary/using-interactive-lessons.mdx",
            destination_assets="",
            mapping_status="website_primary",
        ),
        entry(
            "quantum-mechanics/supplementary/archival-lecture-sources",
            area="supplementary_notes",
            role="lesson",
            conversion_profile="website_primary",
            source_directory="",
            source_markdown="",
            destination_mdx="quantum-mechanics/supplementary/archival-lecture-sources.mdx",
            destination_assets="",
            mapping_status="website_primary",
        ),
        entry(
            "quantum-mechanics/supplementary/qc-foundations-part-b-deutsch-intro",
            area="supplementary_notes",
            role="lesson",
            conversion_profile="website_primary",
            source_directory="ClassNotes/03 QC Foundations",
            source_markdown="QC_Foundations_Part_B_Corrected_Transcription.md",
            destination_mdx="quantum-mechanics/supplementary/qc-foundations-part-b-deutsch-intro.mdx",
            destination_assets="",
            mapping_status="transcript_reference_only",
        ),
    ]
    out.extend(supp)

    return out


def main() -> None:
    payload = {
        "version": 1,
        "description": "Explicit source-to-destination map for published lessons (relative to content source root and website docs/public).",
        "entries": build_entries(),
        "excluded_modules": [
            {
                "module": 9,
                "source_directory": "ClassNotes/09 Quantum Search + Estimation",
                "reason": "Source material only (.txt); not publishable in Phase 3.",
            }
        ],
    }
    MAP_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {len(payload['entries'])} entries to {MAP_PATH}")


if __name__ == "__main__":
    main()