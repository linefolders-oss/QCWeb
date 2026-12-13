---
title: "Archival lecture sources"
description: "How legacy transcripts, slides, and TXT sources relate to on-site lessons — no downloads on this site."
sidebar:
  order: 8
---

# Archival lecture sources

**Supplementary reference** (Phase 8). The legacy vault at `02-Quantum-Mechanics-Class-Notes/` contains **study guides** (`notes.md`), **corrected transcripts**, **slide PDFs**, and **TXT exports**. This website publishes the study guides as Starlight lessons only.

[Supplementary index](/quantum-mechanics/supplementary/) · [Using interactive lessons](/quantum-mechanics/supplementary/using-interactive-lessons/)

## Canonical rule

| Legacy file type | On this site |
|------------------|--------------|
| `notes.md` / `notes/notes.md` | **Published** as module lessons (Modules 01–08) |
| `*Transcription*.md`, `*Corrected Transcript*.md` | **Not republished** — source for editors; content merged into `notes.md` |
| `source-material/*.txt` | **Not published** — speech exports |
| `source-material/*.pdf`, folder `*.pdf` | **Not published** as downloads |
| `Study_Notes.html` | **Not published** — HTML export of the same body as `notes.md` |
| `index.html` (Module 07 hubs) | **Replaced** by Starlight module indexes |
| `03-Quantum-Mechanics-Old-Notes/` | Phase 7 — see [beginner path index](/quantum-mechanics/supplementary/) and `OLD-NOTES-REVIEW.md` |

## Transcript and study guide mapping

| Legacy archival document | Primary on-site lesson |
|--------------------------|----------------------|
| `02-…/01 Mathematical Foundations Part A Transcription.md` | [Mathematical Foundations Part A](/quantum-mechanics/module-02-mathematical-foundations-part-a/mathematical-foundations-part-a/) |
| `02-…/02 Linear Algebra Refresher … Transcription.md` | [Linear algebra refresher](/quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher/) |
| `03-…/QC_Foundations_Part_A_Corrected_Transcription.md` | [QC Foundations Part A](/quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a/) |
| `03-…/QC_Foundations_Part_B_Corrected_Transcription.md` | No separate `notes.md`; distilled in [QC Foundations Part B — Deutsch intro](/quantum-mechanics/supplementary/qc-foundations-part-b-deutsch-intro/) and full treatment in [QC Foundations Part C](/quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c/) |
| `03-…/03 Problem Solving … Corrected Transcription.md` | [QC Foundations linear algebra package](/quantum-mechanics/module-03-qc-foundations/qc-foundations-linear-algebra-package/) |
| `03-…/Quantum_Notes_Updated_Bloch_Sphere/notes.md` | [Bloch sphere updated notes](/quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes/) |
| `04-…/01 Mathematical Foundations Part C Corrected Transcript.md` | [Mathematical Foundations Part C](/quantum-mechanics/module-04-qc-foundations-continued/mathematical-foundations-part-c/) |
| `04-…/02 QC Foundations Part C Corrected Transcript.md` | [QC Foundations Part C](/quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c/) |
| `04-…/03 Gates Corrected Transcript.md` | [Gates and circuits](/quantum-mechanics/module-04-qc-foundations-continued/gates-circuits/) |
| Modules 05–08 `notes.md` + practice/revision MD | Matching `module-05` … `module-08` paths (see [course overview](/quantum-mechanics/)) |

## Alternate draft (not published)

| Legacy file | Status |
|-------------|--------|
| `QC_Foundations_Part_A_ChatGpt.md` | Beginner-style rewrite of Part A; superseded by on-site [QC Foundations Part A](/quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a/) |

## PDF and TXT inventory (archive only)

Twenty **TXT** exports and twenty-two **PDF** slide decks live under `*/source-material/` and lesson folders in the legacy archive. They are **not** copied to `public/downloads/` on this site. Educators may consult them offline in the vault; learners should use the integrated study guides and interactives.

## Maintainers

Regenerate public assets from the legacy archive: `python scripts/reproduce-public-assets.py`. Per-module MDX regeneration: `migrate-qm-modules-01-03.py`, `migrate-qm-module-04.py`, `migrate-qm-modules-05-08.py` (read-only source).