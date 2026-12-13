"""
Migrate QC course modules 05–08 from legacy archive → Starlight MDX + public assets.

Usage:
  python scripts/migrate-qm-modules-05-08.py
  python scripts/migrate-qm-modules-05-08.py --force
  python scripts/migrate-qm-modules-05-08.py --sync-assets
  python scripts/migrate-qm-modules-05-08.py --module 6
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
from pathlib import Path

import sys

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args
from content_sync.migration_paths import (
    DEFAULT_NOTE_CANDIDATES,
    module_dir,
    resolve_notes_file,
)
from content_sync.write_guard import exit_if_write_blocked

PROJECT = Path(__file__).resolve().parent.parent
DOCS = PROJECT / "src/content/docs/quantum-mechanics"
DOWNLOADS = PROJECT / "public/downloads/quantum-mechanics"

# (legacy_mod_dir, module_slug, module_title, module_description, lessons, downloads)
# lesson: (folder, notes_rel, slug, title, description, order, embed_animation_links, supplements)
# supplement: (rel_path, slug, title, order)

MODULES: list[dict] = [
    {
        "num": 5,
        "legacy": "05-Core-Algorithms",
        "slug": "module-05-core-algorithms",
        "title": "Module 05 — Core Algorithms",
        "description": "Eigenvectors, oracles, Deutsch's algorithm, and introductory query algorithms.",
        "lessons": [
            (
                "01 Core Algorithms Part A",
                "notes/notes.md",
                "core-algorithms-part-a",
                "Core Algorithms Part A",
                "Eigenvectors, Pauli gates, parity oracles, phase kickback, and Deutsch's algorithm.",
                2,
                True,
                [],
            ),
            (
                "02 Core Algorithms Part B",
                "notes/notes.md",
                "core-algorithms-part-b",
                "Core Algorithms Part B",
                "Classical querying, Deutsch–Jozsa, Bernstein–Vazirani, and Simon's algorithm.",
                3,
                True,
                [],
            ),
            (
                "03 Gates & Circuit Design Part B",
                "notes.md",
                "gates-circuit-design-part-b",
                "Gates & Circuit Design Part B",
                "Entanglement, teleportation, superdense coding, and CHSH.",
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
        "downloads": [
            ("source-material/01 Core Algorithms Part A.txt", "module-05/01-Core-Algorithms-Part-A.txt"),
            ("source-material/02 Core Algorithms Part B.txt", "module-05/02-Core-Algorithms-Part-B.txt"),
            ("02 Core Algorithms Part B/02 Core Algorithms Part B.pdf", "module-05/02-Core-Algorithms-Part-B.pdf"),
            (
                "03 Gates & Circuit Design Part B/03 Gates & Circuit Design Part B.pdf",
                "module-05/03-Gates-Circuit-Design-Part-B.pdf",
            ),
            (
                "source-material/03 Gates & Circuit Design Part B.txt",
                "module-05/03-Gates-Circuit-Design-Part-B.txt",
            ),
        ],
    },
    {
        "num": 6,
        "legacy": "06-Gates-Circuits-Algorithms",
        "slug": "module-06-gates-circuits-algorithms",
        "title": "Module 06 — Gates, Circuits and Algorithms",
        "description": "Gate identities, Deutsch–Jozsa through Simon, and quantum Fourier transform foundations.",
        "lessons": [
            (
                "01 Gates & Circuit Design (Part C)",
                "notes.md",
                "gates-circuit-design-part-c",
                "Gates & Circuit Design (Part C)",
                "Multi-qubit layouts, Toffoli networks, and circuit identities.",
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
                "notes.md",
                "core-algorithms-part-c",
                "Core Algorithms (Part C)",
                "Query algorithms through Simon and Fourier preview.",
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
                "notes.md",
                "core-algorithms-part-c-qft",
                "Core Algorithms (Part C) — QFT",
                "Roots of unity, Fourier basis, QFT matrix and circuit.",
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
        "downloads": [
            (
                "source-material/01 Gates & Circuit Design (Part C).pdf",
                "module-06/01-Gates-Circuit-Design-Part-C.pdf",
            ),
            (
                "source-material/01 Gates & Circuit Design (Part C).txt",
                "module-06/01-Gates-Circuit-Design-Part-C.txt",
            ),
            (
                "source-material/02 Core Algorithms (Part C).txt",
                "module-06/02-Core-Algorithms-Part-C.txt",
            ),
            (
                "source-material/03 Core Algorithms (Part C).txt",
                "module-06/03-Core-Algorithms-Part-C.txt",
            ),
        ],
    },
    {
        "num": 7,
        "legacy": "07-Gates-Circuits-Algorithms",
        "slug": "module-07-gates-circuits-algorithms",
        "title": "Module 07 — Gates, Circuits and Algorithms",
        "description": "Compilation, routing, QFT circuits, and quantum phase estimation wrap-up.",
        "lessons": [
            (
                "01 Gates Circuit Design Part D",
                "notes/notes.md",
                "gates-circuit-design-part-d",
                "Gates Circuit Design Part D",
                "Coupling maps, SWAP routing, and transpiler concepts.",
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
                "notes/notes.md",
                "core-algorithms-part-e",
                "Core Algorithms (Part E)",
                "Roots of unity, QFT, controlled phases, and phase estimation preview.",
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
                "notes/notes.md",
                "core-algorithms-wrap-up-part-a",
                "Core Algorithms Wrap-up Part A",
                "QPE circuit, precision, and modular arithmetic tools.",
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
        "downloads": [
            (
                "source-material/01 Gates Circuit Design Part D.pdf",
                "module-07/01-Gates-Circuit-Design-Part-D.pdf",
            ),
            (
                "source-material/01 Gates Circuit Design Part D.txt",
                "module-07/01-Gates-Circuit-Design-Part-D.txt",
            ),
            (
                "source-material/02 Core Algorithms (Part E).pdf",
                "module-07/02-Core-Algorithms-Part-E.pdf",
            ),
            (
                "source-material/02 Core Algorithms Part E.txt",
                "module-07/02-Core-Algorithms-Part-E.txt",
            ),
            (
                "source-material/03 Core Algorithms Wrap-up Part A.pdf",
                "module-07/03-Core-Algorithms-Wrap-up-Part-A.pdf",
            ),
            (
                "source-material/03 Core Algorithms Wrap-up Part A.txt",
                "module-07/03-Core-Algorithms-Wrap-up-Part-A.txt",
            ),
        ],
    },
    {
        "num": 8,
        "legacy": "08-Gates-Circuits-Algorithms",
        "slug": "module-08-gates-circuits-algorithms",
        "title": "Module 08 — Gates, Circuits and Algorithms",
        "description": "Period finding, Shor's algorithm, wrap-up, and quantum simulation intro.",
        "lessons": [
            (
                "01 Core Algorithms (Part F)",
                "notes/notes.md",
                "core-algorithms-part-f",
                "Core Algorithms (Part F)",
                "Order finding, period finding, and Shor building blocks.",
                2,
                False,
                [],
            ),
            (
                "02 Core Algorithms Wrap-up (Part B)",
                "notes/notes.md",
                "core-algorithms-wrap-up-part-b",
                "Core Algorithms Wrap-up (Part B)",
                "Full Shor workflow, QPE, and continued fractions.",
                3,
                False,
                [],
            ),
            (
                "03 Gates & Circuit Design (Part E)",
                "notes/notes.md",
                "gates-circuit-design-part-e",
                "Gates & Circuit Design (Part E)",
                "Noise, simulation models, and variational Hamiltonian evolution.",
                4,
                False,
                [],
            ),
        ],
        "downloads": [
            (
                "source-material/01 Core Algorithms (Part F).pdf",
                "module-08/01-Core-Algorithms-Part-F.pdf",
            ),
            (
                "source-material/01 Core Algorithms (Part F).txt",
                "module-08/01-Core-Algorithms-Part-F.txt",
            ),
            (
                "source-material/02 Core Algorithms Wrap-up (Part B).pdf",
                "module-08/02-Core-Algorithms-Wrap-up-Part-B.pdf",
            ),
            (
                "source-material/02 Core Algorithms Wrap-up (Part B).txt",
                "module-08/02-Core-Algorithms-Wrap-up-Part-B.txt",
            ),
            (
                "source-material/03 Gates & Circuit Design (Part E).pdf",
                "module-08/03-Gates-Circuit-Design-Part-E.pdf",
            ),
            (
                "source-material/03 Gates & Circuit Design (Part E).txt",
                "module-08/03-Gates-Circuit-Design-Part-E.txt",
            ),
        ],
    },
]


def load_migrate_qm():
    path = Path(__file__).parent / "migrate-qm-modules-01-03.py"
    spec = importlib.util.spec_from_file_location("migrate_qm", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def migrate_supplement(
    mq,
    ela,
    *,
    legacy_dir: Path,
    src_rel: str,
    out_mdx: Path,
    public_url_root: str,
    public_asset_root: Path,
    title: str,
    description: str,
    sidebar_order: int,
    lesson_url: str,
    force: bool,
) -> dict:
    src = legacy_dir / src_rel
    if not src.is_file():
        raise FileNotFoundError(src)
    if out_mdx.exists() and not force:
        return {"skipped": True, "path": str(out_mdx)}
    text = src.read_text(encoding="utf-8")
    public_img = f"{public_url_root}/images"
    text = mq.rewrite_images(text, public_img, public_url_root)
    text = mq.rewrite_animation_links(text, public_url_root)
    text = text.replace(
        "practice/practice_questions.md",
        f"{lesson_url}-practice/",
    )
    text = text.replace("practice/practice_questions.md", f"{lesson_url}-practice/")
    text = text.replace("\\[", "\n$$\n").replace("\\]", "\n$$\n")
    text = mq.apply_math_pipeline(text, ela)
    text = mq.sanitize_for_mdx(text)
    sections = len(re.findall(r"^## ", text, re.M))
    front = f"""---
title: "{title.replace('"', '\\"')}"
description: "{description.replace('"', '\\"')}"
sidebar:
  order: {sidebar_order}
---

"""
    out_mdx.parent.mkdir(parents=True, exist_ok=True)
    out_mdx.write_text(front + text, encoding="utf-8")
    return {"sections": sections, "embeds": 0, "bytes": out_mdx.stat().st_size}


def lesson_index_lines(mod_url: str, lessons: list, supplements_by_slug: dict) -> str:
    lines = ["## Lessons", ""]
    for row in lessons:
        folder, _notes, slug, title, *_ = row
        lines.append(f"- [{title}]({mod_url}/{slug}/)")
        for sup in row[-1]:
            s_rel, s_slug, s_title, _ = sup
            lines.append(f"  - [{s_title}]({mod_url}/{s_slug}/)")
    lines.append("")
    return "\n".join(lines)


def resolve_lesson_notes(legacy_dir: Path, notes_rel: str) -> Path:
    primary = legacy_dir / notes_rel
    if primary.is_file():
        return primary
    found = resolve_notes_file(notes_rel, *DEFAULT_NOTE_CANDIDATES, base=legacy_dir)
    if found:
        return found
    return primary


def sync_module_assets(mq, mod: dict) -> dict:
    legacy_mod = module_dir(mod["num"])
    mod_public = PROJECT / "public/quantum-mechanics" / mod["slug"]
    stats = []
    for row in mod["lessons"]:
        folder = row[0]
        slug = row[2]
        legacy_dir = legacy_mod / folder
        pub = mod_public / slug
        mq.sync_lesson_media_trees(legacy_dir, pub)
        stats.append({"lesson": slug, "synced": True})
    return {"module": mod["num"], "lessons": stats}


def migrate_module(mq, ela, mod: dict, force: bool) -> dict:
    legacy_mod = module_dir(mod["num"])
    mod_docs = DOCS / mod["slug"]
    mod_url = f"/quantum-mechanics/{mod['slug']}"
    mod_public = PROJECT / "public/quantum-mechanics" / mod["slug"]

    sync_module_assets(mq, mod)

    lesson_rows = mod["lessons"]
    index_body = lesson_index_lines(mod_url, lesson_rows, {})
    hub_note = ""
    if mod["num"] == 7:
        hub_note = (
            "\n\nLegacy HTML `index.html` hub pages in module 07 are replaced by "
            "this Starlight module index and lesson pages."
        )
    mq.write_index(
        mod_docs / "index.md",
        mod["title"],
        mod["description"],
        1,
        f"""{mod["description"]}

{index_body}{hub_note}
""",
    )

    results = []
    for row in lesson_rows:
        (
            folder,
            notes_rel,
            slug,
            title,
            description,
            order,
            embed_links,
            supplements,
        ) = row
        legacy_dir = legacy_mod / folder
        legacy_notes = resolve_lesson_notes(legacy_dir, notes_rel)
        legacy_lesson_dir = legacy_dir if legacy_notes.parent == legacy_dir else legacy_notes.parent
        public_asset_root = mod_public / slug
        public_url_root = f"{mod_url}/{slug}"
        media_root = legacy_dir
        image_dirs = [legacy_dir / "images", media_root / "images"]

        link_rewrites: list[tuple] = []
        if supplements and "practice_questions.md" in supplements[0][0]:
            practice_slug = supplements[0][1]
            link_rewrites.append(
                (
                    re.compile(r"\]\(practice/practice_questions\.md\)"),
                    f"]({mod_url}/{practice_slug}/)",
                )
            )
            link_rewrites.append(
                (
                    re.compile(r"\[`practice/practice_questions\.md`\]"),
                    f"[`Practice questions`]({mod_url}/{practice_slug}/)",
                )
            )

        r = mq.migrate_notes_lesson(
            legacy_notes=legacy_notes,
            out_mdx=mod_docs / f"{slug}.mdx",
            legacy_lesson_dir=legacy_lesson_dir,
            public_asset_root=public_asset_root,
            public_url_root=public_url_root,
            title=title,
            description=description,
            sidebar_order=order,
            ela=ela,
            legacy_image_dirs=image_dirs,
            legacy_media_root=media_root,
            embed_animation_links=embed_links,
            link_rewrites=link_rewrites or None,
            force=force,
        )
        r["slug"] = slug

        lesson_url = f"{mod_url}/{slug}"
        for sup_rel, sup_slug, sup_title, sup_order in supplements:
            sr = migrate_supplement(
                mq,
                ela,
                legacy_dir=legacy_dir,
                src_rel=sup_rel,
                out_mdx=mod_docs / f"{sup_slug}.mdx",
                public_url_root=public_url_root,
                public_asset_root=public_asset_root,
                title=sup_title,
                description=sup_title,
                sidebar_order=sup_order,
                lesson_url=lesson_url,
                force=force,
            )
            sr["slug"] = sup_slug
            results.append(sr)
        results.append(r)

    return {"module": mod["num"], "slug": mod["slug"], "lessons": results}


def main() -> int:
    parser = argparse.ArgumentParser()
    add_source_root_argument(parser)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--sync-assets", action="store_true")
    parser.add_argument("--module", type=int, choices=(5, 6, 7, 8))
    args = parser.parse_args()
    apply_source_root_from_args(args)
    exit_if_write_blocked(force=args.force)
    mq = load_migrate_qm()
    targets = [m for m in MODULES if args.module is None or m["num"] == args.module]

    if args.sync_assets:
        for mod in targets:
            print(json.dumps(sync_module_assets(mq, mod), indent=2))
        return 0

    ela = mq.load_ela()
    report = []
    for mod in targets:
        print(f"Migrating module {mod['num']}…")
        report.append(migrate_module(mq, ela, mod, args.force))

    overview = DOCS / "index.md"
    if overview.is_file() and not args.module:
        text = overview.read_text(encoding="utf-8")
        text = text.replace(
            "modules 01–04 on site.",
            "modules 01–08 on site.",
        )
        text = text.replace(
            "Modules 05–08 remain in the legacy archive until a later migration phase.",
            """5. [Module 05 — Core Algorithms](/quantum-mechanics/module-05-core-algorithms/)
6. [Module 06 — Gates, Circuits and Algorithms](/quantum-mechanics/module-06-gates-circuits-algorithms/)
7. [Module 07 — Gates, Circuits and Algorithms](/quantum-mechanics/module-07-gates-circuits-algorithms/)
8. [Module 08 — Gates, Circuits and Algorithms](/quantum-mechanics/module-08-gates-circuits-algorithms/)

Old Notes and other appendices remain in the legacy archive.""",
        )
        if "Module 05" not in text:
            text = text.replace(
                "4. [Module 04 — QC Foundations Continued](/quantum-mechanics/module-04-qc-foundations-continued/)\n",
                "4. [Module 04 — QC Foundations Continued](/quantum-mechanics/module-04-qc-foundations-continued/)\n"
                "5. [Module 05 — Core Algorithms](/quantum-mechanics/module-05-core-algorithms/)\n"
                "6. [Module 06 — Gates, Circuits and Algorithms](/quantum-mechanics/module-06-gates-circuits-algorithms/)\n"
                "7. [Module 07 — Gates, Circuits and Algorithms](/quantum-mechanics/module-07-gates-circuits-algorithms/)\n"
                "8. [Module 08 — Gates, Circuits and Algorithms](/quantum-mechanics/module-08-gates-circuits-algorithms/)\n\n"
                "Old Notes remain in the legacy archive.\n",
            )
        overview.write_text(text, encoding="utf-8")

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())