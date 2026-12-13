---
title: "Using interactive lessons on this site"
description: "How to study IIT modules with LessonEmbed demonstrations — migrated from legacy README study guides."
sidebar:
  order: 7
---

# Using interactive lessons on this site

**Supplementary reference** (Phase 8). Legacy course folders included README files with study instructions written for local Markdown preview and Obsidian. This site uses **Starlight + `LessonEmbed`** instead.

[Supplementary index](/quantum-mechanics/supplementary/) · [Course overview](/quantum-mechanics/)

## Recommended study order

1. Read the main lesson on this site in order from **Section 1** onward. Later sections assume earlier definitions.
2. When a lesson shows an **interactive** block, use the iframe on the page. If it is empty or too small, use **Open in a new tab** on the embed (provided by `LessonEmbed`).
3. Complete **practice**, **quick revision**, or **solutions** pages when they appear in the sidebar for that module (Modules 05–07).
4. Use the right-hand **On this page** table of contents for long lessons.

## Interactives (HTML demonstrations)

| Legacy pattern | On this website |
|----------------|-----------------|
| `animations/*.html` or `assets/*.html` beside `notes.md` | Copied under `public/quantum-mechanics/...` and embedded with `LessonEmbed` |
| `?embed=1` on iframe URLs | Added automatically by `LessonEmbed` — do not put query strings in MDX `src` |
| `04-Shared-Resources/embed/qm-embed-child.js` | Served at `/embed/qm-embed-child.js` |

Demonstrations are **static HTML + JavaScript** in your browser. They do not require Obsidian, a local Markdown preview, or Python unless a lesson explicitly discusses Qiskit as optional reference code.

Most migrated module 05–08 interactives are **offline-first** (no CDN). Exceptions documented in the project architecture: PreCourse linear-algebra visualization (MathJax CDN), one Module 04 gate explainer (MathJax CDN), and some Essence or QC Foundation package pages.

## What this site does not publish

Per project policy (Phase 6–8 migration):

- **Lecture slide PDFs** and **standalone transcript `.txt` downloads** from the legacy archive are **not** linked as learner downloads.
- **`Study_Notes.html`** monoliths in the legacy Module 04 folders are **not** published; canonical text is the migrated `notes.md` lessons.
- **Raw corrected transcripts** remain in the read-only archive; see [Archival lecture sources](/quantum-mechanics/supplementary/archival-lecture-sources/).

## Accuracy and sources

On-site study guides are built from the legacy **`notes.md`** (or `notes/notes.md`) files, which already incorporated slide corrections and transcript cleanup. Where the professor’s slides and speech disagree, the migrated lessons usually record the **slide-consistent** mathematics and note transcript slips when relevant.

## If something fails to load

1. Run `npm run build` locally or use the deployed static site — interactives must exist under `public/`.
2. For a clean clone without committed `public/` assets, run `python scripts/reproduce-public-assets.py` (read-only legacy copy) before building.
3. Verify paths with `python scripts/verify-lesson-embed-paths.py`.