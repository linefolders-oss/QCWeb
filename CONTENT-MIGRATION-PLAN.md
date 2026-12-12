# Content migration plan — Legacy archive → Astro / Starlight

**Legacy archive (read-only source):** `C:\Personal\QuantumMechanics\Obsidian\MyLearningNotes`  
**Target site:** `C:\Personal\QuantumMechanics\QuantumMechanics-Learning`  
**Analysis date:** 2025-12-12  
**Scope of this document:** inspection, planning, and migration status tracking.

### Migration status (verified 2025-12-12)

| Phase | Status | Notes |
|-------|--------|--------|
| **0 — Embed foundation** | **Complete** | `public/embed/*`, `LessonEmbed.astro`, host origin check in site copy of `qm-embed-host.js` |
| **1 — Pilot 01 Vectors** | **Complete** | `01-vectors.mdx` + `public/.../01-vectors/{images,animations}` |
| **2 — Essence chapters 02–16** | **Complete** | 15 MDX lessons via `scripts/migrate-essence-chapter.py` |
| **3 — Summation & Products** | **Complete** | `summation.mdx`, `products.mdx` via `scripts/migrate-basic-mathematics-topic.py` |
| **4 — QC modules 01–03** | **Complete** | `scripts/migrate-qm-modules-01-03.py`; modules 01–03 on site |
| **5 — Module 04 (QC Foundations continued)** | **Complete** | `scripts/migrate-qm-module-04.py`; 3 lessons + module index |
| **6 — Modules 05–08 (advanced QC)** | **Complete** | `scripts/migrate-qm-modules-05-08.py`; IIT sequence through Module 08 |
| **PDF/TXT learner downloads** | **Removed** | No `public/downloads/`; `copy_download` no-op; `strip_learner_pdf_txt.py` |
| **7 — Old Notes (beginner path)** | **Complete** | Selective review; 6 supplementary MDX pages + 9 images; see `OLD-NOTES-REVIEW.md` |
| **8 — Appendices** | **Complete** | Reference layer: transcripts/PDF/TXT/READMEs reviewed; 3 supplementary pages; see `PHASE-8-APPENDIX-REVIEW.md` |

**Essence track on site (16 chapters):** `src/content/docs/basic-mathematics/essence-linear-algebra/*.mdx` with assets under `public/basic-mathematics/essence-linear-algebra/<slug>/`.

**MDX conversion notes:** Long display math is collapsed to single-line `$$…$$` blocks where needed so MDX does not parse `{` as JSX; `\hat{\mathbf i}` → `\hat\imath`; `\det([…])` → `\det\left([…]\right)`; single-letter `\boxed{x=` → `\boxed{\mathrm x=`; `LessonEmbed` titles use JSON-encoded props.

**Known limitations:** Unicode subscripts in code/backticks (e.g. `a₁`) may warn in KaTeX strict mode; interactive resize not fully validated in a headed browser; chapters **05, 07, 10, 11, 16** have no HTML embedded in `notes.md` (README-only animations not copied).

**Regeneration:** MDX — `python scripts/migrate-essence-chapter.py --all --force` (chapter 01 requires `--force`). Summation/Products: `python scripts/migrate-basic-mathematics-topic.py --all --force`. QM: `migrate-qm-modules-01-03.py`, `migrate-qm-module-04.py`, `migrate-qm-modules-05-08.py` (`--force` for MDX; `--sync-assets` for public/ only).

**Public assets (reproducibility):** Most of `public/` is **not** in git until committed. Without those files, a clean clone serves 404 for every `LessonEmbed`. Either **commit** `public/embed/`, `public/basic-mathematics/`, and `public/quantum-mechanics/`, or run `python scripts/reproduce-public-assets.py` (read-only legacy archive) before build. **PDF/TXT learner downloads are not published** (removed 2025-12; migration scripts skip `copy_download`). Per-area sync: `--sync-assets` on Essence, basics, and QM migration scripts; `sync-01-vectors-assets.py` for chapter 01 only.

**Verification:** `python scripts/verify-lesson-embed-paths.py` — 43 Essence embeds, Summation/Products, all QM `LessonEmbed` paths, `public/embed/*`, and no `?embed=1` in MDX `src` (component adds it).

**Phase 3 pages:** `summation.mdx` (34 `##` sections, 0 images, quiz via `summation_quantum_quiz.html` + standalone `Summation_Basics.html` in `public/basic-mathematics/summation/`). `products.mdx` (8 `##` sections, 13 images, `vector_directions_animation.html` + `quantum_maths_quiz.html` under `public/basic-mathematics/products/assets/`). Summation replaces legacy `srcdoc` quiz iframe with `LessonEmbed`; products reuses Essence math MDX pipeline.

**Phase 4 (QM 01–03):** 14 lesson MDX files + 4 module/course index pages. **Module 01:** nine topic folders have **empty** legacy `notes.md`; site provides placeholder topic pages and `LessonEmbed` for `linear-algebra-lecture-with-visualizations.html` (MathJax 3 + Google Fonts CDN). **Module 02:** full `notes.md` ×2 (77 + 96 `##` sections), 54 shared SVG/JPG images. **Module 03:** QC Foundations Part A (2 HTML embeds + `InteractivePhaseDemo`), linear-algebra package (4 animation embeds, KaTeX CDN in `standard_to_hadamard_basis.html`), Bloch sphere notes (13 images). ~104 public images, 7 HTML interactives.

**Phase 5 (Module 04):** Canonical sources only (`notes.md` per lesson; `Study_Notes.html` monoliths not migrated).

| Lesson | MDX | `##` sections | Embeds | Unique images in notes |
|--------|-----|---------------|--------|------------------------|
| Mathematical Foundations Part C | `mathematical-foundations-part-c.mdx` | 25 | 11 | 16 |
| QC Foundations Part C | `qc-foundations-part-c.mdx` | 33 | 3 | 19 |
| Gates Circuits | `gates-circuits.mdx` | 29 | 7 | 26 |

**Assets copied:** `public/quantum-mechanics/module-04-qc-foundations-continued/assets/` — 21 HTML files (11 demos/quizzes in Part C math, 3 in QC Part C, 7 in Gates), 62 binary assets (PNG/GIF/JPG); legacy `_gen_*.py` generators omitted. **Quizzes integrated via `LessonEmbed`:** `10_four_qubit_quiz`, `14_pauli_x_quiz`, `17_cnot_quiz`, `22_eigen_quiz`, `born_rule_quiz`, `07_hadamard_gate_quiz`, `three_models_knowledge_check` (+ other interactive HTML treated as embeds).

**CDN (runtime):** `assets/t_gate_explainer.html` — [MathJax 3](https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js) (requires network). All other module 04 HTML uses local logic + `/embed/qm-embed-child.js`.

**`Study_Notes.html`:** Inspected for migration priority only; educational body matches canonical `notes.md`. No unique sections merged from monoliths in this phase.

**Tooling:** Extended `migrate-qm-modules-01-03.py` — `assets/` image paths, `04-Shared-Resources` embed rewrite, `sanitize_for_mdx()`. New `scripts/migrate-qm-module-04.py` + `scripts/verify-qm-lesson-embed-paths.py`.

**Verification:** `npm run build` → 44 pages; `python scripts/verify-qm-lesson-embed-paths.py` → 28 QM `LessonEmbed` paths on disk (modules 01–04). KaTeX strict-mode warnings for Unicode subscripts (`₁`, `₂`) and `×` in some lessons — pre-existing pattern. **Browser automation:** not run; embed path + static build only.

**Unresolved / follow-up:** None blocking acceptance. Modules **05–08** remain in legacy archive.

**Phase 6 (Modules 05–08):** `scripts/migrate-qm-modules-05-08.py` — **12** canonical lesson MDX + **9** supporting pages (practice, quick revision, solutions) + **4** module indexes. **153** `##` sections across canonical lessons. **134** HTML files under `public/quantum-mechanics/module-05`–`08` (demos + quizzes; per-lesson `animations/` trees). **68** raster/SVG/GIF images copied (24+30+10+4 by module). **124** new `LessonEmbed` components in modules 05–08 (**152** total QM). Named quiz HTML: `y-gate-quiz`, `oracle-quiz`, `phase-kickback-quiz`, `parity-sum-quiz` (module 05), `knowledge-check-quiz`, `initial-layout-quiz` (module 07); remaining interactives are demos/knowledge checks without `quiz` in the filename. Legacy module **07** `index.html` hub pages **not** migrated (replaced by Starlight module indexes). **CDN:** no external script/CDN dependencies detected in migrated 05–08 HTML (offline-first; inline SVG only). **MDX pipeline:** optional `title` on iframes, `\[ \]` math, `\(` `\)` inline, `\lbrace`/`\rbrace` in inline table math, comparison-operator escapes in tables, `resolve_legacy_asset` path fix for `../animations/`, animation link → `LessonEmbed` for modules 05–06.

**Verification (post–Phase 6):** `verify-lesson-embed-paths.py` — **198** total embeds (43 Essence + 3 basics + 152 QM); `verify-dist-embed-assets.py` — all targets in `dist/`. `npm run build` — **69** pages. Browser interaction testing not performed.

**Phase 7 (Old Notes — selective):** Inspected **28** files under `03-Quantum-Mechanics-Old-Notes/`. **17** Markdown sources reviewed; **0** HTML demos in tree; **9** images synced to `public/quantum-mechanics/supplementary/images/`. Published **6** supplementary MDX pages under `src/content/docs/quantum-mechanics/supplementary/` (index, glossary, why-quantum, classical-bits, gate-geometry, chaining-x-and-h). **11** lesson topics classified as already covered by Modules 01–08 (index maps to main course URLs). **MHT** export inspected — duplicate of MarkdownNotes; not published. No learner PDF/TXT added. Tooling: `scripts/migrate-old-notes-phase7.py`. Inventory: `OLD-NOTES-REVIEW.md`. Starlight sidebar: **Supplementary (beginner path)** autogenerate group.

**Phase 8 (Appendices — reference layer):** Inspected **88** scoped items in `02-Quantum-Mechanics-Class-Notes/` reference layer + `00-Home/` + vault meta (see `PHASE-8-APPENDIX-REVIEW.md`). **9** transcript/transcription MD files, **13** READMEs, **3** Study_Notes.html, **20** TXT, **22** PDF (archive only), **3** index.html hubs — **not** republished as downloads or duplicate lessons. **3** new supplementary MDX: using interactives, archival source map, QC Foundations Part B Deutsch distillate (no legacy `notes.md` for Part B). **0** new HTML/assets. Sidebar label: **Supplementary & reference**. Verification: `scripts/migrate-phase8-appendix.py`.

---

## 1. Executive summary

The legacy archive is a **structured personal course library** (~775 files) spanning:

- **Basic mathematics** — *Essence of Linear Algebra* (16 chapters, each with `notes/notes.md`, README, images, and HTML animations), plus **Summation** and **Products**.
- **IIT Delhi quantum computing class notes** — eight numbered modules (`01`–`08`) with long-form `notes.md` / `notes/notes.md` study guides, hundreds of inline HTML interactives and quizzes, lecture **PDFs** under `source-material/`, and edited **transcripts**.
- **Earlier beginner path** — `03-Quantum-Mechanics-Old-Notes/MarkdownNotes/` (14 topical `notes.md` files, roadmap, glossary, image assets; no HTML animations in that tree).
- **Shared embed stack** — `04-Shared-Resources/embed/` (`qm-embed-child.js`, `qm-embed.css`, `qm-embed-host.js`) used by **148** HTML files for iframe height reporting when `?embed=1`.
- **Dev / meta** — `06-Dev-Tools/` (Python migration scripts), home navigation (`00-Home/`), reorganization reports, one isolation-test folder, one legacy `.mht` export.

**Obsidian is not required.** Vault app config (`.obsidian/`) is already removed. Remaining “Obsidian” mentions are prose in READMEs and reports only.

**Migration strategy:** selective **copy-on-publish** into Starlight content + `public/` assets; preserve original prose and math; convert navigation/embed patterns to web-native equivalents (MDX components, Starlight sidebar, static URLs). Do **not** bulk-copy the entire archive into the Astro repo.

---

## 2. Folder hierarchy and subject inventory

### 2.1 Top-level map

| Folder | Files (approx.) | Role |
|--------|------------------:|------|
| `00-Home/` | 2 | Site map: `Home.md`, `Course-Index.md` |
| `01-Basic-Mathematics/` | 208 | Linear algebra track + Summation + Products |
| `02-Quantum-Mechanics-Class-Notes/` | 514 | Main QC course (modules 01–08) |
| `03-Quantum-Mechanics-Old-Notes/` | 28 | Beginner MarkdownNotes path |
| `04-Shared-Resources/` | 4 | Global embed JS/CSS |
| `06-Dev-Tools/` | 12 | Build/migration scripts (not student-facing) |
| `_qm-iframe-isolation-test/` | 3 | Diagnostic notes/HTML (optional to migrate) |
| Root | few | `Welcome.md`, `REORGANIZATION-REPORT.md`, `folderStructure.txt`, etc. |

### 2.2 Basic mathematics (`01-Basic-Mathematics/`)

| Area | Path pattern | Lessons |
|------|----------------|---------|
| Essence of linear algebra | `Essence of linear algebra/{NN-Chapter}/` | **16** chapters; each has `README.md`, `notes/notes.md` (all 16 present), `images/`, `animations/*.html` |
| Summation | `Summation/` | `notes.md` + `Summation_Basics.html`, `summation_quantum_quiz.html` |
| Products | `Products/` | `notes.md` + `assets/*.html` (quiz + vector animation) |

**Essence chapters (primary study files):**

| Chapter folder | `notes/notes.md` | HTML animations |
|----------------|------------------|----------------:|
| `01-Vectors` | ✓ | 3 |
| `02-Linear Combinations, Span, And Basis Vectors` | ✓ | 3 |
| `03-Linear Transformations And Matrices` | ✓ | 4 |
| `04-Matrix Multiplication As Composition` | ✓ | 4 |
| `05-Three-Dimensional Linear Transformations` | ✓ | 2 |
| `06-The Determinant` | ✓ | 9 |
| `07-Inverse Matrices, Column Space And Null Space` | ✓ | 2 |
| `08-Nonsquare Matrices As Transformations Between Dimensions` | ✓ | 4 |
| `09-Dot Products And Duality` | ✓ | 3 |
| `10-Cross Products` | ✓ | 2 |
| `11-Cross Products In The Light Of Linear Transformations` | ✓ | 2 |
| `12-Cramer's Rule, Explained Geometrically` | ✓ | 3 |
| `13-Change Of Basis` | ✓ | 4 |
| `14-Eigenvectors And Eigenvalues` | ✓ | 11 |
| `15-A Quick Trick For Computing Eigenvalues` | ✓ | 3 |
| `16-Abstract Vector Spaces` | ✓ | 3 |

### 2.3 Quantum class notes (`02-Quantum-Mechanics-Class-Notes/`)

Authoritative module order is documented in `00-Home/Course-Index.md`.

| Module | Folder | Primary entry notes | Notes |
|--------|--------|---------------------|--------|
| 01 | `01-PreCourse-Videos-and-Notes/` | `Notes/01_…` through `Notes/09_…/notes.md` (9 topics) | `linear-algebra-lecture-with-visualizations.html`; PDF in `source-material/` |
| 02 | `02-Mathematical-Foundations-Part-A/` | `01-Mathematical-Foundations-Part-A/notes.md`, `02-Linear-Algebra-Refresher/notes.md` | Transcripts + slides PDFs |
| 03 | `03-QC-Foundations/` | `01-QC-Foundations-Part-A/notes.md`, `03 QC Foundations/notes.md`, `Quantum_Notes_Updated_Bloch_Sphere/notes.md`, etc. | `interactive/phasor-explorer.html`, `speaker-phase-corrected.html`; package animations without embed child on some files |
| 04 | `04-QC-Foundations-Continued/` | `01 Mathematical Foundations Part C/notes.md`, `02 QC Foundations Part C/notes.md`, `03 Gates Circuits/notes.md` | Large `assets/` HTML sets; **`Study_Notes.html`** per lecture (generated monoliths) |
| 05 | `06-Gates-Circuits-Algorithms/` | `01 Core Algorithms Part A/notes/notes.md`, … | Dense animation + quiz HTML in `animations/` |
| 06 | `06-Gates-Circuits-Algorithms/` | `01 Gates & Circuit Design (Part C)/notes.md`, parts B/C | `practice/practice_questions.md` in some modules |
| 07 | `07-Gates-Circuits-Algorithms/` | `notes/notes.md` in three lesson folders | **`index.html`** hub pages + many animations |
| 08 | `08-Gates-Circuits-Algorithms/` | `notes/notes.md` in three lesson folders | Shor/RSA animation suite; PDFs in `source-material/` |

**Supporting material (same tree):**

- **22 PDFs** — mostly under `*/source-material/` (slides/notes for lectures).
- **11 transcript / corrected Markdown files** — long reference sources paired with study `notes.md` (e.g. `QC_Foundations_Part_A_Corrected_Transcription.md`).
- **Practice / revision** — e.g. `practice/practice_questions.md`, `Quick_Revision.md`, `solutions.md` under modules 05–07.

### 2.4 Old beginner path (`03-Quantum-Mechanics-Old-Notes/`)

| Path | Content |
|------|---------|
| `MarkdownNotes/00-learning-roadmap.md` | Ordered reading list (14 lessons) |
| `MarkdownNotes/00-why-quantum-computing/` … `02-quantum-computing-foundations/` | One `notes.md` per topic |
| `MarkdownNotes/assets/` | Images + `image-mapping.md` |
| `Quantum Mechanics.mht` | **Manual review** — legacy single-file web archive |

### 2.5 Shared resources

| File | Purpose |
|------|---------|
| `04-Shared-Resources/embed/qm-embed-child.js` | Iframe child: `?embed=1` → `postMessage` height + inject `qm-embed.css` |
| `04-Shared-Resources/embed/qm-embed.css` | Embed layout chrome |
| `04-Shared-Resources/embed/qm-embed-host.js` | Parent listener (optional on static site) |
| `04-Shared-Resources/embed/README.txt` | Legacy Obsidian plugin note (ignore for Astro) |

---

## 3. File counts by type

**Total files under archive:** **775** (all entries visited via filesystem enumeration).

| Extension / type | Count | Migration role |
|------------------|------:|----------------|
| `.md` | 118 | Starlight pages (`.md` or `.mdx`) |
| `.html` | 236 | `public/` interactives or future Astro ports |
| `.png` | 183 | `public/` or `src/assets/` |
| `.svg` | 103 | Same |
| `.jpg` | 29 | Same |
| `.gif` | 19 | Same |
| `.pdf` | 22 | `public/downloads/` or linked static files |
| `.js` (learning) | 2 | Shared embed scripts (copy to `public/embed/`) |
| `.css` (learning) | 1 | `qm-embed.css` |
| `.txt` | 39 | Transcripts/readmes — mostly reference, not primary pages |
| `.py` | 17 | Dev tools — do not deploy |
| `.json` | 2 | Dev reports |
| `.pyc` | 2 | Ignore |
| `.mht` | 1 | Manual review |
| Other | few | `.gitkeep`, `folderStructure.txt`, etc. |

**Primary lesson anchors:** **60** files named `notes.md` (including nested `notes/notes.md`).

---

## 4. Important lessons and learning topics

### 4.1 Navigation sources to recreate in Starlight

| Legacy file | Use on new site |
|-------------|-----------------|
| `00-Home/Home.md` | Splash / collections page |
| `00-Home/Course-Index.md` | Ordered sidebar for QC modules |
| `03-Quantum-Mechanics-Old-Notes/MarkdownNotes/00-learning-roadmap.md` | Optional “Beginner path” sidebar group |

### 4.2 High-value study guides (by module)

| Legacy path | Topic |
|-------------|--------|
| `01-Basic-Mathematics/Essence of linear algebra/01-Vectors/notes/notes.md` | Vectors, coordinates, addition, scaling |
| `01-Basic-Mathematics/Summation/notes.md` | Summation notation for QC |
| `02-…/03-QC-Foundations/01-QC-Foundations-Part-A/notes.md` | Intuition: polarizers, Bloch sphere, gates, entanglement intro |
| `02-…/02-Mathematical-Foundations-Part-A/02-Linear-Algebra-Refresher/notes.md` | $\mathbb{C}^2$, inner products, bases |
| `02-…/04-QC-Foundations-Continued/01 Mathematical Foundations Part C/notes.md` | Tensors, measurement, multi-qubit (heavy HTML) |
| `02-…/05-Core-Algorithms/01 Core Algorithms Part A/notes/notes.md` | Deutsch, oracles, eigenvectors |
| `02-…/07-Gates-Circuits-Algorithms/02 Core Algorithms (Part E)/notes/notes.md` | QFT / QPE building blocks |
| `02-…/08-Gates-Circuits-Algorithms/01 Core Algorithms (Part F)/notes/notes.md` | Period finding / Shor narrative |

### 4.3 Reference / non-primary (keep in archive or appendix)

- `*Corrected_Transcription.md` / `*Transcription.md` — source fidelity, not first-class nav pages unless needed.
- `Study_Notes.html` — HTML exports of the same content as `notes.md`; **prefer `notes.md` as canonical** when migrating.
- `06-Dev-Tools/**` — maintainer scripts only.

---

## 5. Interactive HTML inventory and dependencies

### 5.1 Classification (236 HTML files)

| Class | Count | Description | Astro reuse |
|-------|------:|-------------|-------------|
| **Embed-enabled interactives** | **148** | Ends with `<script src="…/04-Shared-Resources/embed/qm-embed-child.js">` | Copy HTML + embed assets to `public/`; fix script URL to site root `/embed/qm-embed-child.js`; wrap in MDX iframe component with sensible `min-height` or optional host resize |
| **Standalone chapter animations** | **~58** | Self-contained `<style>` + inline `<script>`; **no** `qm-embed-child` (mostly Essence chapters 05–07, 09–11, 16; some QC Foundation package animations) | Open directly or iframe; add embed script later if dynamic height needed |
| **Quiz / knowledge-check HTML** | **14** | `*quiz*.html` (see list below) | iframe in lesson; same embed rules as other assets |
| **Study monoliths** | **3** | `Study_Notes.html` in QC Foundations Continued | **Do not migrate as primary** — duplicate of Markdown notes |
| **Module hub pages** | **3** | `index.html` in Gates/Circuits modules 07 | Replace with Starlight index pages linking to animations |
| **Test / diagnostic** | **2+** | `_qm-iframe-isolation-test/`, `local-iframe-test.html` | Skip unless documenting embed behavior |
| **Other** | **remainder** | PreCourse visualization, Summation pages, animation_01–09 naming in modules 05–06, etc. | Per-file review |

### 5.2 Embed dependency chain

```
notes.md  →  <iframe data-qm-embed src=".../foo.html?embed=1" height="120">
foo.html  →  inline CSS + logic + <script src=".../qm-embed-child.js">
qm-embed-child.js  →  loads qm-embed.css, measures [data-qm-embed-root], postMessage to parent
```

**Implications for Astro:**

- **Without** a parent host script, iframes may stay at a small fixed height unless you set explicit `height`/`min-height` or add a thin `LessonEmbed.astro` host (port of `qm-embed-host.js` logic).
- **Standalone tab** links (`href="../animations/animation-01.html"` without `?embed=1`) work without embed child (child script no-ops when not embedded).

### 5.3 HTML with external CDN / MathJax (manual check when migrating)

| File | External deps |
|------|----------------|
| `01-Basic-Mathematics/Summation/Summation_Basics.html` | CDN references (grep hit) |
| `02-…/01-PreCourse-Videos-and-Notes/linear-algebra-lecture-with-visualizations.html` | CDN |
| `02-…/03-QC-Foundations/03 QC Foundations/animations/standard_to_hadamard_basis.html` | CDN |
| `02-…/04-QC-Foundations-Continued/03 Gates Circuits/assets/t_gate_explainer.html` | CDN |

These need network or vendored libs in production unless adapted.

### 5.4 Representative paths (embed-enabled)

| Lesson | Example HTML |
|--------|----------------|
| Vectors | `01-Basic-Mathematics/.../01-Vectors/animations/animation-01.html` |
| QC Foundations A | `02-…/03-QC-Foundations/interactive/phasor-explorer.html` |
| Math Foundations C | `02-…/04-QC-Foundations-Continued/01 Mathematical Foundations Part C/assets/19_projectors_viz.html` |
| Core Algorithms A | `02-…/05-Core-Algorithms/01 Core Algorithms Part A/animations/deutsch-algorithm-interactive.html` |
| Shor suite | `02-…/08-Gates-Circuits-Algorithms/01 Core Algorithms (Part F)/animations/period-finding.html` |

### 5.5 Quiz HTML files

1. `01-Basic-Mathematics/Products/assets/quantum_maths_quiz.html`  
2. `01-Basic-Mathematics/Summation/summation_quantum_quiz.html`  
3. `02-…/04-QC-Foundations-Continued/01 Mathematical Foundations Part C/assets/10_four_qubit_quiz.html`  
4. `…/14_pauli_x_quiz.html`  
5. `…/17_cnot_quiz.html`  
6. `…/22_eigen_quiz.html`  
7. `02-…/02 QC Foundations Part C/assets/born_rule_quiz.html`  
8. `02-…/03 Gates Circuits/assets/07_hadamard_gate_quiz.html`  
9. `02-…/05-Core-Algorithms/01 Core Algorithms Part A/animations/oracle-quiz.html`  
10. `…/parity-sum-quiz.html`  
11. `…/phase-kickback-quiz.html`  
12. `…/y-gate-quiz.html`  
13. `02-…/07-Gates-Circuits-Algorithms/01 Gates Circuit Design Part D/animations/initial-layout-quiz.html`  
14. `…/knowledge-check-quiz.html`  

---

## 6. Shared assets inventory

| Asset | Location | Used by |
|-------|----------|---------|
| `qm-embed-child.js` | `04-Shared-Resources/embed/` | 148 HTML files |
| `qm-embed.css` | same | Loaded dynamically by child script |
| `qm-embed-host.js` | same | Legacy parent (optional Astro port) |
| Chapter `images/` | Beside Essence / QC notes | Markdown `![...](../images/...)` |
| Lesson `assets/` / `animations/` | Per QC module | Linked from `notes.md` and iframes |
| PDFs | `*/source-material/*.pdf` | Cited in READMEs and notes front matter |
| Old notes images | `03-…/MarkdownNotes/assets/` | Linked from beginner path notes |

---

## 7. Markdown conversion requirements

### 7.1 Minimal-change candidates (standard Markdown + math)

- Most **`notes.md`** bodies use headings, lists, tables, `$$` / `$` math, and relative links — compatible with Starlight + KaTeX **after** path rewrites.
- **Old Notes** path uses standard `[text](path)` links in roadmap — easy to port.
- **Wikilinks** are **rare** (only a handful in `00-Home/Home.md`, `Welcome.md`, reorganization report) — convert to Starlight paths.

### 7.2 MDX / HTML requirements

| Pattern | Occurrence | Action |
|---------|------------|--------|
| `<iframe data-qm-embed …>` | **~153** embeds across **24** study `notes.md` files | Use **MDX** + `LessonEmbed.astro` (or raw HTML if allowed) with updated `src` pointing at `public/` URLs |
| Inline HTML `<p>`, `<strong>` | Common in Essence + QC notes | MDX or enable raw HTML in markdown |
| Anchor TOC links `#1-how-this-lecture…` | QC Foundations A, others | Verify Starlight heading slug rules; adjust anchors if needed |
| Relative links to other lessons | e.g. QC Part A → Linear Algebra Refresher | Map to Starlight routes in same collection |
| Links to `.md` from HTML footers | e.g. animation → `../notes/notes.md` | Point to Starlight lesson URL on migration |

### 7.3 Files with no iframe embeds (simpler first passes)

Examples: many **PreCourse** `notes.md`, **Old Notes** topics, some module READMEs — mostly prose + images.

### 7.4 Do not rewrite educational prose

Migration edits should be limited to: frontmatter, links, asset paths, embed markup, and Starlight callout syntax — not pedagogy.

---

## 8. Obsidian-specific syntax to convert

| Syntax | Found? | Conversion |
|--------|--------|------------|
| `[[wikilinks]]` | Yes, **&lt;10** instances in home/welcome/report | `[label](/path/)` |
| `![[embed]]` | **No** matches in `.md` | — |
| Obsidian callouts (`> [!note]`) | **No** widespread use | Use Starlight `:::note` / custom `.learning-callout` if desired |
| `data-qm-embed` iframes | **Yes**, primary embed pattern | Astro component + static HTML URLs |
| Vault-relative URIs | **No** | — |
| Block-reference embeds | **No** | — |

---

## 9. Proposed Astro / Starlight structure (do not create yet)

Mirror **subject → course → lesson**, aligned with existing sidebar groups:

```
src/content/docs/
  index.mdx                          # home (from 00-Home)
  basic-mathematics/
    index.md                         # Essence + Summation + Products overview
    essence-linear-algebra/
      01-vectors.mdx                 # from notes/notes.md
      …
    summation.mdx
    products.mdx
  quantum-mechanics/
    index.md                         # Course-Index
    pre-course/
      01-introduction-to-linear-algebra.md
      …
    mathematical-foundations/
      part-a.md
      linear-algebra-refresher.md
    qc-foundations/
      part-a.md
      …
    … (modules 04–08 mirrored)
  beginner-path/                     # optional: Old Notes
    roadmap.md
    why-quantum-computing.md
    …

public/
  basic-mathematics/
    essence-linear-algebra/01-vectors/animations/…   # copied HTML + images
  quantum-mechanics/
    qc-foundations/interactive/…
  embed/
    qm-embed-child.js
    qm-embed.css
    qm-embed-host.js                               # optional
  downloads/
    qc-foundations/01-qc-foundations-part-a-slides.pdf
```

**Naming:** URL-safe slugs (lowercase, hyphens); keep legacy folder names in `public/` only where needed to avoid breaking relative links inside HTML until scripts are bulk-rewritten.

**Starlight sidebar:** explicit `order` + `autogenerate` per section; replace `index.html` hubs with collection index pages.

---

## 10. Recommended reusable Astro components

Based on patterns **actually present** in the archive:

| Component | Evidence in archive | Purpose |
|-----------|---------------------|---------|
| `LessonEmbed.astro` | 153× `data-qm-embed` iframes, height `120` | Consistent iframe, title, border, optional resize host |
| `InteractiveLink.astro` | “Open in full tab” links under iframes | Secondary navigation |
| `CheckYourUnderstanding.astro` | Sections “Check your understanding” + numbered lists | Styled exercise blocks |
| `PracticeQuestions.astro` | `practice_questions.md`, “Practice questions” sections in QC notes | End-of-lesson drills |
| `StudyTip.astro` | Blockquote “How to study” in Essence notes | Callout styling |
| `PdfSourceLink.astro` | PDF filenames in note headers | Link to `/downloads/...` |
| `QuizEmbed.astro` | 14 quiz HTML files | Thin wrapper over `LessonEmbed` with min-height tuned for quizzes |
| `InteractivePhaseDemo.astro` | Already exists; overlaps `phasor-explorer` / phase section | Use for QC Part A §9 after pilot |

Avoid creating unused abstractions (e.g. generic “FormulaReference”) until a second lesson needs the same markup.

---

## 11. Migration risks and dependencies

| Risk | Detail | Mitigation |
|------|--------|------------|
| Embed height | Legacy notes use `height="120"` + postMessage | Port host listener or set generous `min-height`; test each lesson |
| Broken relative paths in HTML | Depth-varying `../../../../04-Shared-Resources/...` | Centralize embed at `/embed/`; batch-rewrite on copy |
| Duplicate sources | `Study_Notes.html` vs `notes.md` | Migrate Markdown only |
| Lesson cross-links | QC modules reference each other | Maintain slug map spreadsheet |
| CDN-only HTML | 4 files use external scripts | Vendor or document online requirement |
| Large pages | Some `notes.md` &gt; 1k lines | Acceptable in Starlight; watch build time |
| Math edge cases | `\begin{bmatrix}`, `\lvert`, etc. | Already KaTeX-oriented; test in build |
| PDF licensing / size | 22 PDFs | Static hosting; link don’t inline |
| `.mht` file | Unknown structure | Manual review before any import |
| Transcripts vs notes drift | Two files per lecture | Treat `notes.md` as canonical; transcripts as appendix |

---

## 12. Phased migration sequence

| Phase | Scope | Outcomes |
|-------|--------|----------|
| **0 — Foundation** | ✅ Copy `public/embed/*`; `LessonEmbed.astro` | Done |
| **1 — Pilot** | ✅ **01 Vectors** (see §13) | `01-vectors.mdx` live |
| **2 — Essence track** | ✅ Chapters 02–16 + images/animations | Complete (sidebar autogenerate) |
| **3 — Short basics** | ✅ Summation, Products | `summation.mdx`, `products.mdx` + `public/basic-mathematics/{summation,products}` |
| **4 — QC modules 01–03** | ✅ PreCourse, Math Foundations Part A, QC Foundations | On site under `quantum-mechanics/module-0*` |
| **5 — QC Foundations continued** | ✅ Module 04 three lectures | `migrate-qm-module-04.py`; highest iframe density in QC track to date |
| **6 — Algorithms & circuits** | Modules 05–08 | Batch animation publishing under `public/quantum-mechanics/...` |
| **7 — Beginner path** | Old Notes 14 lessons | **Done (selective):** `quantum-mechanics/supplementary/` — not a full duplicate of 14 lessons; map + glossary + 4 topic pages |
| **8 — Appendices** | Transcripts, READMEs, Part B transcript | **Done:** supplementary reference pages; archive-only PDF/TXT |

Migrate **one lesson end-to-end** (md + images + html + internal links) before batching within a module.

---

## 13. Recommended pilot lesson

### Primary pilot: **Essence of Linear Algebra — Chapter 01 Vectors**

**Legacy canonical file:**  
`01-Basic-Mathematics/Essence of linear algebra/01-Vectors/notes/notes.md`

**Reasons:**

1. **Self-contained** — clear TOC, minimal cross-module dependencies (no prerequisite links to other QC modules).
2. **Representative mix** — KaTeX math, PNG diagrams, **3** embed iframes, **3** animations, “Check your understanding” sections.
3. **Moderate size** — large but not the largest in the archive; good for shaking out MDX + asset pipeline.
4. **Repeating pattern** — success here clones directly to chapters 02–16 (same `notes/notes.md` + `animations/` layout).
5. **Low CDN risk** — animations are self-contained; embed child is the only shared dependency.

**Pilot success criteria:**

- Starlight page renders all math and images.
- Three animations work in iframe and in new tab.
- Sidebar + prev/next navigation defined.
- `npm run build` clean.

### Secondary pilot (after primary): **QC Foundations Part A — §9 Global vs relative phase**

**Legacy file:** `02-Quantum-Mechanics-Class-Notes/03-QC-Foundations/01-QC-Foundations-Part-A/notes.md` (sections 9–9.3)

**Reasons:** Aligns with existing `InteractivePhaseDemo.astro`; exercises `phasor-explorer.html` and `speaker-phase-corrected.html`; validates QC module linking to Linear Algebra Refresher.

---

## Appendix A — Markdown files with `data-qm-embed` iframes

| File | Embed count |
|------|------------:|
| `01-…/01-Vectors/notes/notes.md` | 3 |
| `01-…/02-Linear Combinations…/notes/notes.md` | 3 |
| `01-…/03-Linear Transformations…/notes/notes.md` | 4 |
| `01-…/04-Matrix Multiplication…/notes/notes.md` | 4 |
| `01-…/06-The Determinant/notes/notes.md` | 7 |
| `01-…/08-Nonsquare Matrices…/notes/notes.md` | 4 |
| `01-…/09-Dot Products…/notes/notes.md` | 1 |
| `01-…/12-Cramer's Rule…/notes/notes.md` | 3 |
| `01-…/13-Change Of Basis/notes/notes.md` | 3 |
| `01-…/14-Eigenvectors…/notes/notes.md` | 8 |
| `01-…/15-A Quick Trick…/notes/notes.md` | 3 |
| `01-Basic-Mathematics/Products/notes.md` | 2 |
| `01-Basic-Mathematics/Summation/notes.md` | 1 |
| `02-…/03-QC-Foundations/01-QC-Foundations-Part-A/notes.md` | 2 |
| `02-…/04-QC-Foundations-Continued/01 Mathematical Foundations Part C/notes.md` | 11 |
| `02-…/04-QC-Foundations-Continued/02 QC Foundations Part C/notes.md` | 3 |
| `02-…/04-QC-Foundations-Continued/03 Gates Circuits/notes.md` | 7 |
| `02-…/05-Core-Algorithms/01 Core Algorithms Part A/notes/notes.md` | 10 |
| `02-…/07-…/01 Gates Circuit Design Part D/notes/notes.md` | 9 |
| `02-…/07-…/02 Core Algorithms (Part E)/notes/notes.md` | 11 |
| `02-…/07-…/03 Core Algorithms Wrap-up Part A/notes/notes.md` | 8 |
| `02-…/08-…/01 Core Algorithms (Part F)/notes/notes.md` | 14 |
| `02-…/08-…/02 Core Algorithms Wrap-up (Part B)/notes/notes.md` | 15 |
| `02-…/08-…/03 Gates & Circuit Design (Part E)/notes/notes.md` | 13 |

**Total:** ~**153** production embeds (+3 in isolation-test folder).

---

## Appendix B — Inspection limits

| Item | Status |
|------|--------|
| All 775 files | Enumerated and typed |
| All 236 HTML | Classified by embed script presence; content not line-by-line reviewed |
| All 118 MD | Grep + spot reads for syntax patterns; not every file read in full |
| `Study_Notes.html` | Header + structure confirmed; full 7k+ line bodies not audited |
| `Quantum Mechanics.mht` | **Not opened** — classify as manual review |
| `.pyc` | Ignored (bytecode) |