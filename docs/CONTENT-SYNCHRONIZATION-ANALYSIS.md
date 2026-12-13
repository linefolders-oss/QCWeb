# Content synchronization — Phase 1 analysis

**Branch:** `feature/content-synchronization`  
**Date:** 2025-12-13  
**Scope:** Analysis and documentation only. No implementation in this phase.

## 1. Executive summary

Three workspaces participate in the content lifecycle:

| Workspace | Role today | Role target |
|-----------|------------|-------------|
| `C:\Personal\QuantumMechanics\Obsidian\MyLearningNotes` | Reorganized vault; **hard-coded input** for all Python migration scripts | To be retired |
| `C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics` | Original authoring tree; **more Markdown, different layout** than Obsidian | **Permanent source** |
| `C:\Personal\QuantumMechanics\QuantumMechanics-Learning` | Astro/Starlight **website** (`src/content/docs`, `public`) | **Publication target** |

The **website does not read** Obsidian or Linefolders at runtime. Import is **manual/offline** via Python scripts that expect the **Obsidian vault layout** (hyphenated module folders, `notes/notes.md` for Essence, etc.). Linefolders uses **different folder names and note filenames** (e.g. `notes/lecture-notes.md`, spaces in `ClassNotes` paths, **no `notes.md`** under ClassNotes in a quick inventory). **Retargeting script paths to Linefolders root is insufficient** without a structural mapping or discovery layer.

**Obsidian deletion readiness:** **Not yet safe** for migration tooling alone. **Safer** for *published* content if `QuantumMechanics-Learning` + Linefolders are treated as canonical and Obsidian is only a duplicate of a subset of material. Before delete: preserve **Module 09** planning in Linefolders, confirm **Old Notes / supplementary** material in Linefolders (`MyNotes`), and replace **migration path dependencies**.

---

## 2. Current architecture

```mermaid
flowchart LR
  subgraph sources [Authoring sources]
    LF[Linefolders QuantumMechanics]
    OBS[MyLearningNotes vault]
  end
  subgraph offline [Offline import]
    PY[migrate-*.py / reproduce-public-assets.py]
  end
  subgraph site [QuantumMechanics-Learning]
    MDX[src/content/docs MDX]
    PUB[public HTML images]
    BUILD[npm run build]
    NODE[Node server + APIs]
  end
  subgraph cloud [Supabase]
    CAT[courses / lessons]
    PROG[lesson_progress]
  end

  LF -.->|historical lineage| OBS
  OBS -->|scripts expect this layout| PY
  PY --> MDX
  PY --> PUB
  MDX --> BUILD
  PUB --> BUILD
  BUILD --> NODE
  MDX -->|npm run sync:catalog| CAT
  NODE --> PROG
```

**Conversion path used historically:** Legacy `notes.md` (and related assets) → Python transforms → Starlight MDX + `public/` URLs → optional `npm run sync:catalog` → Supabase lesson catalogue.

---

## 3. Proposed future architecture (Phase 2+)

```mermaid
flowchart LR
  LF[Linefolders - single source]
  SYNC[Content sync tool - new]
  SITE[QuantumMechanics-Learning]
  LF --> SYNC
  SYNC --> SITE
  SITE -->|sync:catalog| SB[(Supabase)]
```

Goals:

1. **One configurable source root** (Linefolders), not Obsidian.
2. **Discovery** of modules, lessons, `notes.md` / `lecture-notes.md` / practice files, HTML, images.
3. **Idempotent sync** into `src/content/docs` + `public/` with stable lesson IDs.
4. **No automatic sync on Render build**; catalogue sync remains explicit (`npm run sync:catalog`).
5. **Reuse** conversion functions from `migrate-essence-chapter.py` and `migrate-qm-modules-01-03.py` where possible.

---

## 4. Workspace inventory (excluding node_modules, dist, .git, caches)

### 4.1 MyLearningNotes (Obsidian)

| Area | Purpose |
|------|---------|
| `00-Home` | Wiki-style hubs (2 files) — not on website |
| `01-Basic-Mathematics` | Essence, Summation, Products |
| `02-Quantum-Mechanics-Class-Notes` | Modules 01–08 (hyphenated names) |
| `03-Quantum-Mechanics-Old-Notes` | Beginner/supplementary source (~17 `.md`) |
| `04-Shared-Resources/embed` | Shared `qm-embed-*.js`, `qm-embed.css` |
| `06-Dev-Tools` | Dev/test utilities (~11 files) |

**Counts (approx.):** 116 `.md`, 235 `.html`.

### 4.2 Linefolders (`QuantumMechanics-Linefolders\QuantumMechanics`)

| Area | Purpose |
|------|---------|
| `BasicMaths` | Essence, Summation, Products (parallel to Obsidian basic math) |
| `ClassNotes` | Modules 01–08 **+ Module 09** (`09 Quantum Search + Estimation`, **empty** of `.md`/`.html` at audit) |
| `embed` | Embed scripts + dev extras (`patch-workspace-embeds.py`, `mpe-fixture.html`, tests) |
| `MyNotes` | 17 `.md` (similar count to Obsidian Old Notes) |
| `.crossnote`, `.vscode` | Editor/tooling |
| Top-level | `config.js`, `parser.js`, `head.html`, `style.less`, `MarkdownNotes` (not present as dir; Obsidian Old Notes used `MarkdownNotes/assets`) |

**Counts (approx.):** 226 `.md`, 239 `.html` (includes dev/tsconfig HTML).

**Naming:** Spaces and `&` in folder names (e.g. `01 PreCourseVideos&Notes`) vs Obsidian `01-PreCourse-Videos-and-Notes`.

### 4.3 QuantumMechanics-Learning (website)

| Area | Purpose |
|------|---------|
| `src/content/docs` | 77 `.md`/`.mdx` Starlight lessons |
| `public` | 209 `.html` demos + images (site subset of legacy HTML) |
| `public/embed` | 3 production embed files |
| `scripts` | Migration, verify, strip utilities; `sync-learning-catalog.ts` |
| `src/lib/learning` | `discover-catalog.ts`, `lesson-id.ts`, `sync-catalog.ts` |

**Trackable lessons (discover-catalog):** **64** (18 basic + 38 QM modules + 8 supplementary).

---

## 5. Migration and utility script inventory

**Total relevant automation scripts:** **17** (16 Python under `scripts/`, plus `scripts/sync-learning-catalog.ts`).

| Script | Purpose | Legacy input | Output | Hard-coded legacy path | Reuse / replace |
|--------|---------|--------------|--------|------------------------|-----------------|
| `migrate-essence-chapter.py` | Essence chapter MDX + `public/` assets | `MyLearningNotes\01-Basic-Mathematics\Essence of linear algebra\<chapter>\notes\notes.md` | `src/content/docs/basic-mathematics/essence-linear-algebra/*.mdx`, `public/basic-mathematics/essence-linear-algebra/` | `LEGACY_ELA` → vault Essence root | **Reuse** conversion; **replace** path + Linefolders note names |
| `migrate-basic-mathematics-topic.py` | Summation, Products | `01-Basic-Mathematics\Summation`, `Products` | basics MDX + public | `LEGACY_ROOT` | Reuse via `load_ela_module()` |
| `migrate-qm-modules-01-03.py` | QM modules 01–03 MDX + assets | `02-Quantum-Mechanics-Class-Notes` | `quantum-mechanics/module-0N-*` | `LEGACY_QC` | **Core** QM conversion; refactor for discovery |
| `migrate-qm-module-04.py` | Module 04 | `...\04-QC-Foundations-Continued` | module-04 docs + shared `assets/` public | `LEGACY_MOD` | Reuse via `load_migrate_qm()` |
| `migrate-qm-modules-05-08.py` | Modules 05–08 + supplements/practice MD | `LEGACY_QC` + per-module table | module 05–08 MDX + per-lesson public trees | `LEGACY_QC`, `MODULES[]` | **Static lesson table**; extend for module 09+ |
| `migrate-old-notes-phase7.py` | Supplementary beginner path | `03-Quantum-Mechanics-Old-Notes` | supplementary MDX + images | `LEGACY`, `LEGACY_IMAGES` | Reuse for old-notes pattern |
| `migrate-phase8-appendix.py` | Appendix / reference MDX | Under vault `03-Quantum-Mechanics-Old-Notes` / QC tree | supplementary pages | `LEGACY_QC` root vault | Reuse; inventory-driven |
| `reproduce-public-assets.py` | Rebuild **all** `public/` lesson assets | Calls sync functions; embed from `04-Shared-Resources/embed` | `public/**` | Vault embed + indirect via imports | **Replace** orchestrator for Linefolders |
| `sync-01-vectors-assets.py` | Chapter 01 assets only | Essence `01-Vectors` | `public/.../01-vectors/` | Vault path | Merge into general asset sync |
| `build-01-vectors-mdx.py` | One-off 01 MDX | Single `notes.md` path | `01-vectors.mdx` | Vault | **Retire** (superseded) |
| `strip_obsolete_embed_instructions.py` | Remove Obsidian-era prose from MDX | N/A (in-repo MDX) | In-place MDX | — | **Keep** as post-processor |
| `strip_learner_pdf_txt.py` | Strip PDF/TXT download refs | In-repo MDX | In-place MDX | — | Keep |
| `verify-lesson-embed-paths.py` | MDX `LessonEmbed` → `public/` | `src/content/docs` | — | — | **Keep** |
| `verify-dist-embed-assets.py` | Post-build `dist/client/` assets | `dist/` | — | — | **Keep** |
| `verify-qm-lesson-embed-paths.py` | QM-only embed check | `quantum-mechanics` docs | — | — | Optional; subset of verify-lesson |
| `sync-learning-catalog.ts` | Supabase `courses`/`lessons` | `src/content/docs` (discover-catalog) | PostgreSQL | — | **Keep**; not legacy import |

**Script dependencies (importlib):**

- `migrate-basic-mathematics-topic.py` → `migrate-essence-chapter.py`
- `migrate-qm-module-04.py`, `migrate-qm-modules-05-08.py` → `migrate-qm-modules-01-03.py`
- `reproduce-public-assets.py` → essence, basics, QM 01–03, 04, 05–08 modules
- `sync-01-vectors-assets.py` → `migrate-essence-chapter.py`

**Dynamic new modules:** **No.** Module 05–08 lessons are **hard-coded** in `MODULES[]`. Module 09 is **not** in any script. Essence chapters use fixed `CHAPTERS[]` list (02–16).

---

## 6. Obsidian dependency inventory

| Reference | Classification |
|-----------|----------------|
| `scripts/migrate-*.py`, `reproduce-public-assets.py`, `sync-01-vectors-assets.py`, `build-01-vectors-mdx.py` `LEGACY_*` paths | **Migration / asset sync dependency** |
| `scripts/reproduce-public-assets.py` → `04-Shared-Resources/embed` | **Asset sync** |
| `PROJECT-ARCHITECTURE.md`, `CONTENT-MIGRATION-PLAN.md`, `OLD-NOTES-REVIEW.md`, `PHASE-8-APPENDIX-REVIEW.md` | **Historical documentation** |
| `scripts/strip_obsolete_embed_instructions.py` (comment) | **Development utility** |
| `src/content/docs/.../using-interactive-lessons.mdx` (mentions Obsidian) | **Published content** (explains what site does *not* use) |
| `src/**` runtime, `middleware.ts`, APIs, `npm run build` | **No Obsidian dependency** |

**Active Obsidian dependencies (runtime/build/deploy):** **0**  
**Migration dependencies on vault path:** **10** Python files  

Obsidian the **application** is not required.

---

## 7. Source-to-destination directory mapping

### 7.1 Top-level

| Obsidian (`MyLearningNotes`) | Linefolders | Website (`src/content/docs` + `public`) |
|------------------------------|-------------|----------------------------------------|
| `01-Basic-Mathematics` | `BasicMaths` | `basic-mathematics/` |
| `02-Quantum-Mechanics-Class-Notes` | `ClassNotes` | `quantum-mechanics/module-0N-*/` |
| `03-Quantum-Mechanics-Old-Notes` | `MyNotes` (partial overlap) | `quantum-mechanics/supplementary/` |
| `04-Shared-Resources/embed` | `embed/` | `public/embed/` |
| `00-Home` | — | — (splash + Starlight sidebar) |
| `06-Dev-Tools` | dev files under `embed/` | — |

### 7.2 Basic mathematics

| Content | Obsidian lesson root | Linefolders | Website MDX slug | Website public |
|---------|---------------------|-------------|------------------|----------------|
| Essence ch. 01–16 | `01-Basic-Mathematics/Essence of linear algebra/<CHAPTER_FOLDER>/` | `BasicMaths/Essence of linear algebra/<same chapter folders>/` | `basic-mathematics/essence-linear-algebra/<slug>.mdx` | `public/basic-mathematics/essence-linear-algebra/<slug>/` |
| Summation | `01-Basic-Mathematics/Summation` | `BasicMaths/Summation` | `basic-mathematics/summation.mdx` | `public/basic-mathematics/summation/` |
| Products | `01-Basic-Mathematics/Products` | `BasicMaths/Products` | `basic-mathematics/products.mdx` | `public/basic-mathematics/products/` |

**Essence note file convention:**

| Workspace | Primary notes file (ch. 01 example) |
|-----------|-------------------------------------|
| Obsidian (scripts expect) | `notes/notes.md` |
| Linefolders (observed) | `notes/lecture-notes.md` (**mismatch**) |

### 7.3 Quantum modules (01–08)

| Module | Obsidian folder | Linefolders folder | Website docs slug |
|--------|-----------------|--------------------|-------------------|
| 01 | `01-PreCourse-Videos-and-Notes` | `01 PreCourseVideos&Notes` | `module-01-pre-course/` |
| 02 | `02-Mathematical-Foundations-Part-A` | `02 Mathematical Foundations Part A` | `module-02-mathematical-foundations-part-a/` |
| 03 | `03-QC-Foundations` | `03 QC Foundations` | `module-03-qc-foundations/` |
| 04 | `04-QC-Foundations-Continued` | `04 QC Foundations Continued` | `module-04-qc-foundations-continued/` |
| 05–08 | `05-Core-Algorithms` … `08-Gates-Circuits-Algorithms` | `05 Core Algorithms` … `08 Gates, Circuit Design And Core Algorithms` | `module-05-core-algorithms/` … `module-08-gates-circuits-algorithms/` |
| **09** | **Not present** | `09 Quantum Search + Estimation` (**empty**) | **Not on site** |

Lesson folders inside modules use **long names with spaces** in both trees but differ in punctuation (`01-QC-Foundations-Part-A` vs `01 QC Foundations Part A`). Scripts encode **Obsidian names** in Python tuples (`MODULES[]`, `migrate-qm-modules-01-03.py`).

### 7.4 Supplementary (site)

Published under `quantum-mechanics/supplementary/` (8 trackable pages): glossary, why-quantum-computing, chaining-x-and-h-gates, classical-bits-and-reversibility, gate-geometry-on-the-unit-circle, qc-foundations-part-b-deutsch-intro, using-interactive-lessons, archival-lecture-sources (+ index).

Sourced historically from **Old Notes** / Phase 7–8 migration from vault, not from ClassNotes.

---

## 8. Files exclusive or divergent across workspaces

### 8.1 Hash / filename sampling

| Pair | Result |
|------|--------|
| `qm-embed-child.js` (vault `04-Shared-Resources/embed` vs Linefolders `embed`) | **SHA-256 identical** (3709 bytes) |
| Essence `01-Vectors` `notes/notes.md` | **Obsidian has** `notes/notes.md`; **Linefolders** uses `notes/lecture-notes.md` (path mismatch) |
| HTML by basename | **0** basenames only in Obsidian; **4** only in Linefolders (`head.html`, `mpe-fixture.html`, `tslib*.html` — dev) |

### 8.2 Classification summary

| Category | Examples |
|----------|----------|
| **Identical** (embed child) | Shared embed JS between vault and Linefolders |
| **Renamed / relocated** | `01-Basic-Mathematics` ↔ `BasicMaths`; `02-Quantum-Mechanics-Class-Notes` ↔ `ClassNotes` |
| **Modified / transformed** | All published MDX vs source `notes.md` (KaTeX, `LessonEmbed`, frontmatter) |
| **Obsidian-only trees** | `00-Home`, `06-Dev-Tools` — preserve in Linefolders or archive if needed |
| **Linefolders-only** | Module **09** folder; dev embed tooling; extra `.md` volume (226 vs 116) |
| **Website-only** | Generated MDX transforms, `sample-lesson.mdx`, Starlight `index.mdx`, auth pages |
| **Generated reproducible** | `dist/`, `.astro/`, `node_modules/` |

### 8.3 Important Obsidian-only material (before delete)

| Location | Recommendation |
|----------|----------------|
| `00-Home`, `Welcome.md`, `Course-Index.md` | Low value on site; copy to Linefolders `MyNotes` or docs if wanted |
| `06-Dev-Tools` | Merge useful parts into Linefolders `embed/` or Learning `scripts/` |
| `04-Shared-Resources/embed/README.txt` | Document in `public/embed/README` if needed |
| `03-Quantum-Mechanics-Old-Notes` | Ensure parity with Linefolders `MyNotes` + site `supplementary/` |
| Module 01–08 content | **Prefer Linefolders + site**; Obsidian is largely a reorganized duplicate |

**Website `public/` (209 HTML) vs Obsidian (235 HTML):** fewer on site due to consolidation (shared module-04 `assets/`, deduplication, non-lesson HTML excluded).

---

## 9. Content conversion (existing behavior)

Handled primarily in **`migrate-essence-chapter.py`** and **`migrate-qm-modules-01-03.py`** (extended by 04, 05–08):

| Concern | Mechanism |
|---------|-----------|
| Markdown → MDX | Read `notes.md`; write `.mdx` with YAML frontmatter (`title`, `description`, `sidebar.order`) |
| LaTeX / KaTeX | `normalize_single_line_display_math`, `promote_inline_math_with_braces`, `shorten_hat_macros`, `fix_boxed_identifier_colon`, `fix_det_bracket_syntax`; site uses `remark-math` / `rehype-katex` at build |
| Obsidian syntax | Limited; `strip_obsolete_embed_instructions.py` on MDX output |
| Images | Rewrite `../images/` → absolute `/public/...` paths; copy files |
| HTML iframes | Regex → `<LessonEmbed src="..." minHeight=... />`; `estimate_min_height()` heuristics |
| HTML assets | `copy_and_patch_html()` — inject `/embed/qm-embed-child.js`, strip legacy vault embed paths |
| Practice questions | Extra MD → separate MDX slugs (e.g. `*-practice.mdx`, `*-solutions.mdx`) in `MODULES[]` supplements |
| Slugs / URLs | Hard-coded tables (`CHAPTERS`, `MODULES`, per-script lesson tuples) |
| PDF/TXT downloads | `copy_download()` no-op; `strip_learner_pdf_txt.py` |

**Overwrite risk:** Scripts support `--force` (module QM, essence). Re-running without `--force` skips some files (e.g. `01-vectors`). **Re-running with `--force` can overwrite hand-edited MDX** in the Learning repo.

**Reusable functions to retain:** `copy_and_patch_html`, `normalize_single_line_display_math`, QM `sanitize_for_mdx`, iframe/LessonEmbed transforms, image URL rewriting, `estimate_min_height`, strip scripts.

**Hard-coded logic:** Essence `CHAPTERS[]`, QM `MODULES[]` lesson list, module 04 lesson triple, empty pre-course topic stubs, Bloch/package paths.

---

## 10. Automatic discovery feasibility (Linefolders)

**Observed organization patterns:**

| Pattern | Where | Sync implication |
|---------|-------|------------------|
| `notes/notes.md` | Obsidian Essence, many QM lessons | Current scripts |
| `notes/lecture-notes.md` | Linefolders Essence ch. 01 | **Must map** |
| `notes.md` at lesson root | Some QM modules (Obsidian) | Scripted |
| `notes/notes.md` nested | Core algorithms folders | Scripted in 05–08 |
| `practice/practice_questions.md` | QM 05–08 | Supplement MDX |
| Standalone `.md` in `MyNotes` | Linefolders / Old Notes | Manual / phase7-style |
| `assets/` vs `animations/` vs `images/` | Module-dependent | Per-module rules in QM scripts |

**Module 09:** Folder exists in Linefolders only; **no lesson files** at audit — future discovery must add module metadata + Starlight sidebar + `MODULES`-equivalent config.

**Exclude from publication:** `source-material/*.txt`, `*.pdf` (policy: no learner PDF/TXT), `06-Dev-Tools`, `_qm-iframe-*`, `node_modules`, `.crossnote`, README-only hubs, empty `notes.md` stubs unless intentionally generated.

**Site-side discovery (already exists):** `discover-catalog.ts` scans **`src/content/docs` only**, not Linefolders.

---

## 11. Website integration (future modules/lessons)

| Mechanism | New module/lesson impact |
|-----------|---------------------------|
| `astro.config.mjs` Starlight `sidebar` | New **module group** or autogenerate `directory` entry required for navigation |
| Prerendered Starlight pages | New MDX under `src/content/docs/quantum-mechanics/...` |
| `discover-catalog.ts` / `lesson-id.ts` | New slugs auto-detected **after** MDX exists; stable **lesson `id` = slug path** |
| `npm run sync:catalog` | Upserts Supabase lessons; archives missing IDs |
| Progress / URLs | **Risk:** renaming slug breaks lesson ID; use archive status, not delete |
| Pagefind search | Rebuild on `npm run build` |
| Render | No change; still env `PUBLIC_SUPABASE_*` at build |

**Risks:** New module 09 needs sidebar config + course mapping in `courseSlugForLessonId` / `COURSE_DEFINITIONS` if it is a new course bucket (likely still `quantum-mechanics`).

---

## 12. Supabase integration risks

- Catalogue rows keyed by **stable lesson `id`** (slug). Sync archives lessons removed from `discover-catalog` output; **progress rows retained** (`ON DELETE RESTRICT` on `lesson_id`).
- Adding lessons: totals update dynamically; users see new incomplete lessons.
- **Do not** run `sync:catalog` against wrong project on Render (service role is local-only by design).
- No DB changes required in Phase 1.

---

## 13. Application baseline and test results (2025-12-13)

| Item | Value |
|------|--------|
| Git branch | `feature/content-synchronization` |
| Working tree | **Clean** (no unstaged changes at audit) |
| Trackable lessons | **64** |
| Content files | **77** `.md`/`.mdx` |
| `public/` HTML demos | **209** |
| QM modules on site | **01–08** (+ supplementary) |
| Module 09 on site | **No** |

**Commands:**

| Command | Result |
|---------|--------|
| `npm test` | **Pass** — 4 files, 14 tests |
| `npm run build` | **Pass** (~58s server build); sitemap skipped (no `site` in config) |
| `python scripts/verify-lesson-embed-paths.py` | **Pass** — 198 `LessonEmbed` paths |
| `python scripts/verify-dist-embed-assets.py` | **Pass** — roots `dist/client/`; 198 paths + 3 embed files |

**npm scripts:** `dev`, `start` (dev), `build`, `start:production`, `preview`, `test`, `sync:catalog`.

---

## 14. Recommended implementation approach (Phase 2+)

1. **`scripts/legacy_paths.py` or env `CONTENT_SOURCE_ROOT`** pointing to Linefolders (no Obsidian paths).
2. **Canonical layout adapter** — map Linefolders names → internal keys (module number, lesson slug), or normalize Linefolders folder names once.
3. **Note file resolver** — try `notes/notes.md`, `notes/lecture-notes.md`, `notes.md`, `notes/notes.md` per lesson.
4. **Extract** shared conversion into importable package (`content_sync/` or `scripts/lib/`).
5. **Discovery pass** — walk Linefolders; emit manifest JSON (modules, lessons, assets, hashes, mtime).
6. **Sync driver** — compare manifest to site; update MDX/public; optional `--dry-run`.
7. **Post-process** — `strip_obsolete_embed_instructions.py`, `verify-lesson-embed-paths.py`.
8. **Catalogue** — `npm run sync:catalog` after MDX lands.
9. **Starlight** — template or checklist for new module sidebar blocks (module 09).
10. **Deprecation** — mark Obsidian paths read-only in docs; do not delete vault until Linefolders parity verified.

---

## 15. Proposed files to create or modify (later phases)

| File | Action |
|------|--------|
| `docs/CONTENT-SYNC-WORKFLOW.md` | Authoring checklist (Phase 2) |
| `scripts/legacy_paths.py` or `.env.example` `CONTENT_SOURCE_ROOT` | Config |
| `scripts/content_sync/` (new package) | Discovery + sync |
| `scripts/migrate-*.py` | Thin wrappers or deprecated after port |
| `PROJECT-ARCHITECTURE.md`, `CONTENT-MIGRATION-PLAN.md` | Point to Linefolders |
| `astro.config.mjs` | Module 09 sidebar when content exists |
| `src/lib/learning/catalog.ts` | Only if new course slug needed |

**Do not modify in Phase 1** (completed): application code, migrations, source workspaces.

---

## 16. Risks and mitigation

| Risk | Mitigation |
|------|------------|
| Linefolders layout ≠ script expectations | Discovery + path resolver; do not simple path replace |
| `--force` overwrites polished MDX | Default dry-run; timestamp diff; backup branch |
| Lesson slug change breaks progress | Immutable IDs; archive old lessons |
| Module 09 added only in Linefolders | Explicit module manifest + sidebar PR |
| Fewer HTML files on site than vault | Verify script checks **referenced** embeds only (already does) |
| Duplicate authoring in LF + site | Declare Learning repo or LF as single write target per lesson |
| Obsidian deleted before LF parity | Run file-level audit on `MyNotes` vs supplementary; export 00-Home if needed |

---

## 17. Obsidian deletion readiness

| Criterion | Status |
|-----------|--------|
| Site runs without Obsidian | **Yes** |
| All published lessons in Learning repo | **Yes** (modules 01–08 + supplementary + basics) |
| Migration scripts work without Obsidian | **No** — paths still vault |
| Linefolders has full Superset of educational assets | **Partial** — more `.md`, different paths; module 09 placeholder; Essence uses `lecture-notes.md` |
| Unique Obsidian HTML not in Linefolders | **Basenames: none** (by filename survey) |
| Obsidian-only low-value trees | `00-Home`, `06-Dev-Tools` |

**Recommendation:** **Do not delete Obsidian yet** until (1) Linefolders is confirmed to contain all material you care about (`MyNotes`, ClassNotes, BasicMaths), (2) Phase 2 sync prototype reads Linefolders successfully, (3) optional export of `00-Home` / dev tools if needed.

---

## 18. Outstanding questions

1. Is **`notes/lecture-notes.md`** the new standard for Essence in Linefolders (vs `notes/notes.md`)?
2. Where will **Module 09** lesson files live (folder naming, `notes.md` location)?
3. Should **authoring** happen only in Linefolders with sync to Learning, or **directly in MDX** for edits?
4. Is **`MyNotes`** the canonical home for former **Old Notes**, and is it complete vs site supplementary?
5. Should **`reproduce-public-assets.py`** be replaced entirely by Linefolders-first sync?
6. Commit **`public/`** to git for Render clones, or always run asset sync post-clone?

---

*End of Phase 1 analysis.*