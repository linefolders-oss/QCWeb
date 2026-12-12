# Old Notes review — Phase 7

**Legacy source (read-only):** `C:\Personal\QuantumMechanics\Obsidian\MyLearningNotes\03-Quantum-Mechanics-Old-Notes\`  
**Review date:** 2025-12-12  
**Site target:** `src/content/docs/quantum-mechanics/supplementary/` + `public/quantum-mechanics/supplementary/images/`

## Summary

| Metric | Count |
|--------|------:|
| Total files inspected | **28** |
| Markdown files reviewed | **17** (14 lessons + README + roadmap + glossary) |
| HTML files reviewed | **0** (none in Old Notes tree) |
| Raster images reviewed | **9** (+ `image-mapping.md`, `.gitkeep`) |
| MHT archive | **1** |
| Classification **A** (already covered) | **11** |
| Classification **B** (integrated without duplicate lesson) | **0** (unique B material published as named supplementary pages instead of editing IIT lessons) |
| Classification **C** (new supplementary pages) | **6** pages |
| Classification **D** (excluded) | **6** meta/duplicate items |
| Interactive HTML migrated | **0** |
| Images copied to `public/` | **9** |

## Complete inventory

| Source file | Folder | Type | Topic | vs Modules 01–08 | Class | Action | Target on site |
|-------------|--------|------|-------|------------------|-------|--------|----------------|
| `README.md` | `MarkdownNotes/` | MD | TOC / meta | N/A | D | Do not migrate; replaced by supplementary index | — |
| `00-learning-roadmap.md` | `MarkdownNotes/` | MD | Study order | Overlaps module sequence | D | Folded into supplementary index mapping table | [supplementary/index](/quantum-mechanics/supplementary/) |
| `glossary.md` | `MarkdownNotes/` | MD | Term definitions | Partial overlap per-lesson glossaries | C | Publish as glossary | [supplementary/glossary](/quantum-mechanics/supplementary/glossary/) |
| `assets/image-mapping.md` | `MarkdownNotes/assets/` | MD | Rename map for OneNote export | Meta | D | Record only | — |
| `assets/images/.gitkeep` | `MarkdownNotes/assets/images/` | placeholder | — | — | D | — | — |
| `00-why-quantum-computing/notes.md` | `MarkdownNotes/` | MD | Motivation, Moore's law, Shor/Grover | Broader than any single IIT lesson | C | New supplementary page | [why-quantum-computing](/quantum-mechanics/supplementary/why-quantum-computing/) |
| `01-scalars-and-vectors/notes.md` | `MarkdownNotes/01-mathematical-foundations/` | MD | Scalars vs vectors | Module 01 pre-course | A | Link from index only | [02-scalars-and-vectors](/quantum-mechanics/module-01-pre-course/02-scalars-and-vectors/) |
| `02-vector-notation-and-bra-ket/notes.md` | `MarkdownNotes/01-mathematical-foundations/` | MD | Dirac notation | Modules 02–03 | A | Index map only | Module 02 refresher, Module 03 Part A |
| `03-matrix-multiplication/notes.md` | `MarkdownNotes/01-mathematical-foundations/` | MD | Matrix–vector product | Modules 01–02 | A | Index map only | Module 01 matrix ops |
| `04-complex-numbers-and-unitary-matrices/notes.md` | `MarkdownNotes/01-mathematical-foundations/` | MD | Complex numbers, unitary check | Modules 02–03 | A | Index map only; unit circle image reused on supplementary geometry page | Module 03 linear algebra package |
| `05-tensor-products/notes.md` | `MarkdownNotes/01-mathematical-foundations/` | MD | Tensor product, entanglement teaser | Modules 02, 04 | A | Index map only | Math foundations Part C / module 02 |
| `01-classical-bits-and-reversibility/notes.md` | `MarkdownNotes/02-quantum-computing-foundations/` | MD | Reversible vs set-0/set-1 | Module 03–04 (partial) | C | Beginner-focused supplementary page (set-0/set-1 tables unique at this level) | [classical-bits-and-reversibility](/quantum-mechanics/supplementary/classical-bits-and-reversibility/) |
| `04-the-qubit/notes.md` | `MarkdownNotes/02-quantum-computing-foundations/` | MD | Qubit, measurement | Module 03 | A | Index map only | Bloch sphere, QC foundations |
| `05-pauli-x-gate/notes.md` | `MarkdownNotes/02-quantum-computing-foundations/` | MD | Pauli-X | Module 04 gates | A | Diagrams on supplementary geometry page only | Module 04 gates-circuits |
| `06-hadamard-gate/notes.md` | `MarkdownNotes/02-quantum-computing-foundations/` | MD | Hadamard | Module 04 gates | A | Diagrams on supplementary geometry page only | Module 04 gates-circuits |
| `07-combining-x-and-h/notes.md` | `MarkdownNotes/02-quantum-computing-foundations/` | MD | XHXHX chain, global phase | Mentioned in later modules; no duplicate walkthrough | C | Supplementary walkthrough + circuit PNGs | [chaining-x-and-h-gates](/quantum-mechanics/supplementary/chaining-x-and-h-gates/) |
| `02-representing-multiple-qubits/notes.md` | `MarkdownNotes/02-quantum-computing-foundations/` | MD | Multi-qubit tensor product | Module 04 | A | Index map only | gates-circuits, math Part C |
| `03-cnot-gate/notes.md` | `MarkdownNotes/02-quantum-computing-foundations/` | MD | CNOT, Toffoli mention | Module 04 gates (extensive) | A | Index map only | gates-circuits §14 Toffoli |
| `horizontal-vector-v.png` | `assets/images/` | PNG | Vector diagram | Module 01 images differ | D | Not referenced by migrated supplementary pages | — |
| `two-dimensional-vector-x.png` | `assets/images/` | PNG | Vector diagram | A lesson content | D | Not copied (unused on site) | — |
| `unit-circle-vectors.jpg` | `assets/images/` | JPG | Normalization circle | Similar ideas in Module 03+ | C | Copied; used on geometry page | `public/.../unit-circle-vectors.jpg` |
| `two-dimensional-complex-vector-space.png` | `assets/images/` | PNG | \|0⟩, \|1⟩ basis | Module 03 assets | D | Not copied (unused) | — |
| `superposition-qubit-state.png` | `assets/images/` | PNG | Superposition | Module 03 | D | Not copied (unused) | — |
| `pauli-x-unit-circle.jpg` | `assets/images/` | JPG | X geometry | Unique beginner diagram | C | Copied | supplementary geometry page |
| `hadamard-unit-circle.jpg` | `assets/images/` | JPG | H geometry | Unique beginner diagram | C | Copied | supplementary geometry page |
| `circuit-xhxhx-from-ket0.png` | `assets/images/` | PNG | Circuit diagram | Unique | C | Copied | chaining-x-and-h page |
| `circuit-xhxhx-from-minus-ket0.png` | `assets/images/` | PNG | Circuit diagram | Unique | C | Copied | chaining-x-and-h page |
| `Quantum Mechanics.mht` | `03-Quantum-Mechanics-Old-Notes/` | MHTML | OneNote export (Dec 2022) | Duplicates MarkdownNotes + prerequisite checklist | D | Not published; inspected via text search (Moore's law, tensor product phrases match migrated MD) | — |

## Duplicates and exclusions

- **Eleven lesson topics** are adequately covered by Modules 01–08; republishing them would duplicate hundreds of pages of IIT material already on the site.
- **No HTML animations** exist in Old Notes; nothing to embed with `LessonEmbed`.
- **No PDF/TXT** in Old Notes folder; policy unchanged.
- **MHT** is a full OneNote single-file archive (~100k+ lines). The curated **MarkdownNotes** tree is the canonical extraction; MHT adds no unique educational sections worth a separate import.
- **Unused images** (scalars, bra-ket, qubit superposition PNGs) were not copied because no published supplementary page references them. They remain in the legacy archive if needed later.

## Unique content integrated

| Content | Where published |
|---------|-----------------|
| Moore's law process table, application list, intellectual motivation | `why-quantum-computing.mdx` |
| Compact glossary | `glossary.mdx` |
| Set-0 / set-1 irreversible matrix examples | `classical-bits-and-reversibility.mdx` |
| Pauli-X / Hadamard unit-circle JPGs + prose | `gate-geometry-on-the-unit-circle.mdx` |
| XHXHX step-by-step + circuit PNGs + reversibility | `chaining-x-and-h-gates.mdx` |
| Old Notes → IIT lesson mapping | `supplementary/index.mdx` |

## Tooling

- `scripts/migrate-old-notes-phase7.py` — copies the nine image files listed in the script (skips unchanged bytes).
- Existing MDX/KaTeX pipeline; no new dependencies.

## Verification (2025-12-12)

Run after changes:

- `npm run build`
- `python scripts/verify-lesson-embed-paths.py`
- `python scripts/verify-dist-embed-assets.py`

Browser interaction testing: not performed in this phase.

## Unresolved / follow-up

- Optional: add links from Module 03 Part A to supplementary classical-bits page (not required for Phase 7 acceptance).
- Unused legacy images could be linked from a future “visual primer” only if a clear gap appears in the IIT track.

## Legacy archive

No files under `MyLearningNotes` were modified or deleted.