# Phase 8 appendix review

**Scope (from `CONTENT-MIGRATION-PLAN.md` §12):** Legacy material **outside** `03-Quantum-Mechanics-Old-Notes/` (Phase 7 complete). Focus: **reference / appendix** layer of `02-Quantum-Mechanics-Class-Notes/` plus top-level vault navigation and meta — **not** re-migrating canonical `notes.md` lessons (Phases 4–6).

**Review date:** 2025-12-12  
**Legacy archive:** read-only, unchanged.

## Phase 8 scope summary

| In scope | Out of scope (already done or excluded) |
|----------|------------------------------------------|
| Corrected transcripts & transcriptions | All `notes.md` / `notes/notes.md` → Modules 01–08 |
| `source-material/*.txt`, folder `*.pdf` | `01-Basic-Mathematics/` (Phases 1–3) |
| `Study_Notes.html`, Module 07 `index.html` hubs | `03-Quantum-Mechanics-Old-Notes/` (Phase 7) |
| Module README study instructions | `04-Shared-Resources/embed/` (Phase 0) |
| `QC_Foundations_Part_A_ChatGpt.md` | `06-Dev-Tools/` |
| `00-Home/`, root `Welcome.md`, reports | `_qm-iframe-isolation-test/` (diagnostic) |
| Part B transcript (no `notes.md`) | Learner PDF/TXT **downloads** on site |

**Ambiguity in plan:** Phase 8 is not a separate folder name; it means “remaining appendix material” per §4.3 and §12. This review interpreted that as the **reference layer** above, not re-scanning 236 HTML files already copied with Phases 4–6.

## Summary counts

| Metric | Count |
|--------|------:|
| **Total files inspected** (Phase 8 scope) | **88** |
| Source directories reviewed | **6** areas (see below) |
| Classification **A** (already on site / infrastructure) | **52** |
| Classification **B** (integrated into existing) | **0** (no IIT lesson edits) |
| Classification **C** (new supplementary pages) | **3** |
| Classification **D** (excluded) | **33** |
| Supplementary sections updated | **1** (supplementary `index.mdx`) |
| New appendices created | **3** MDX pages |
| Interactive demonstrations migrated | **0** |
| Assets copied | **0** |
| PDF/TXT published | **0** |

## Source directories reviewed

1. `02-Quantum-Mechanics-Class-Notes/` — transcripts, READMEs, Study_Notes, TXT/PDF, Part B transcript  
2. `00-Home/` — `Home.md`, `Course-Index.md`  
3. Vault root — `Welcome.md`, `REORGANIZATION-REPORT.md`  
4. `04-Shared-Resources/embed/` — confirm site parity  
5. `_qm-iframe-isolation-test/` — confirm skip  
6. Cross-check `src/content/docs/quantum-mechanics/` — Phases 4–7 intact  

## Inventory (representative)

### A — Already covered on site

| Item | Reason |
|------|--------|
| 27× canonical `notes.md` / practice MD under `02-…/` | Migrated Modules 01–08 (+ practice/revision pages) |
| 169× lesson HTML under `02-…/` | Copied to `public/quantum-mechanics/` with Phases 4–6 |
| `04-Shared-Resources/embed/*` | `public/embed/` |
| `QC_Foundations_Part_A_Corrected_Transcription.md` | Body in [QC Foundations Part A](/quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a/) |
| Problem Solving corrected transcription | [Linear algebra package](/quantum-mechanics/module-03-qc-foundations/qc-foundations-linear-algebra-package/) |
| Module 02–04 corrected transcripts | Matching module 02–04 MDX lessons |
| `00-Home/Course-Index.md` | [Course overview](/quantum-mechanics/) module list |

### C — New supplementary pages

| Page | Source / rationale |
|------|-------------------|
| [using-interactive-lessons](/quantum-mechanics/supplementary/using-interactive-lessons/) | Legacy README study workflow → Starlight + `LessonEmbed` |
| [archival-lecture-sources](/quantum-mechanics/supplementary/archival-lecture-sources/) | Transcript/PDF/TXT map to on-site lessons |
| [qc-foundations-part-b-deutsch-intro](/quantum-mechanics/supplementary/qc-foundations-part-b-deutsch-intro/) | **Only** legacy `QC_Foundations_Part_B_Corrected_Transcription.md` (no `notes.md`); distilled takeaways + pointers to Part C / Core Algorithms A |

### D — Excluded

| Item | Reason |
|------|--------|
| 20× `source-material/*.txt` | Policy: no TXT downloads; content in `notes.md` |
| 22× PDF slide decks | Policy: no PDF downloads |
| 3× `Study_Notes.html` | Duplicate of `notes.md` |
| 3× Module 07 `index.html` | Replaced by Starlight indexes |
| 13× lesson `README.md` | Hub text; animation tables redundant with lesson embeds; study tips migrated to **using-interactive-lessons** |
| `QC_Foundations_Part_A_ChatGpt.md` | Alternate Part A draft; superseded by canonical lesson |
| `01-PreCourse/Notes/00_Index.md` | Empty file |
| `_qm-iframe-isolation-test/*` | Obsidian diagnostic only |
| `06-Dev-Tools/**` | Maintainer scripts |
| `Welcome.md`, `REORGANIZATION-REPORT.md` | Vault meta, not learner content |
| `00-Home/Home.md` | Obsidian wikilink hub; site has splash + sidebars |
| Republishing full transcript MD files | Would duplicate integrated study guides |

### Files not fully line-audited

| Item | Limitation |
|------|------------|
| 22 PDFs | Filenames and folders verified; binary content not transcribed into MDX |
| 20 TXT exports | Spot-checked Problem Solving TXT header; not republished |
| `Study_Notes.html` | Structure confirmed duplicate of `notes.md` (Phase 5); bodies not diffed line-by-line |

## Unique material integrated

- Part B **fair-coin / trick-coin** motivation, **Quirk vs Qiskit** classroom note, and **three closing takeaways** on reversible oracles, phase kickback, and interference — on [qc-foundations-part-b-deutsch-intro](/quantum-mechanics/supplementary/qc-foundations-part-b-deutsch-intro/).
- Legacy README **offline interactive** guidance — on [using-interactive-lessons](/quantum-mechanics/supplementary/using-interactive-lessons/).
- Full **transcript ↔ lesson** mapping — on [archival-lecture-sources](/quantum-mechanics/supplementary/archival-lecture-sources/).

## Tooling

- `scripts/migrate-phase8-appendix.py` — Phase 8 verification (no PDF/TXT in `public/downloads/`, lists archival paths).
- No new asset copy script required (0 files copied).

## Verification

```text
npm run build
python scripts/verify-lesson-embed-paths.py
python scripts/verify-dist-embed-assets.py
python scripts/migrate-phase8-appendix.py
```

Browser interaction testing: not performed.

## Unresolved / follow-up

- None blocking Phase 8 acceptance. Further transcript-only lectures without `notes.md` could receive the same **distilled supplementary** pattern if added to the archive later.

## Legacy archive

No modifications to `MyLearningNotes`.