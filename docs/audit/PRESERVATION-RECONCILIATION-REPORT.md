# Preservation reconciliation report

Generated: `preservation-decisions.json` (see `generated_at` field).

## Executive summary

The preservation manifest listed **245** unmatched Obsidian files (244 `unique_educational_material` + 1 `requires_human_review`). After **content-aware comparison** (not SHA-256 alone):

| Reconciliation class | Count | Meaning |
|----------------------|------:|---------|
| **equivalent_after_verified_transformation** | **177** | Same educational HTML/MD after embed-path normalization and whitespace/wiki-link normalization |
| **archive_only** | **39** | README/index or Obsidian-local copies with no LF match |
| **requires_reconciliation** | **15** | Basename match but real content drift (6 HTML, 9 MD) |
| **requires_migration_into_linefolders** | **13** | Supplementary / old-notes paths worth copying into `MyNotes/` or related LF areas |
| **requires_manual_review** | **1** | `README.txt` (non-Markdown) |

**Key finding:** **177 of 183** unmatched HTML files are **equivalent** to Linefolders or website copies once production embed patching is applied. Unmatched SHA-256 alone **overstated** unique Obsidian educational risk.

### By media type (unmatched manifest set)

| Type | Total | Equivalent | Reconcile | Migrate | Archive | Manual |
|------|------:|-----------:|----------:|--------:|--------:|-------:|
| HTML | 183 | 177 | 6 | 0 | 0 | 0 |
| Markdown | 61 | 0 | 9 | 13 | 39 | 0 |
| Other (README.txt) | 1 | — | — | — | — | 1 |

## Task 1 — Methodology

### HTML

1. Load Obsidian HTML from `C:\Personal\QuantumMechanics\Obsidian\…`
2. Apply `prepare_html_content()` (same as migration: `/embed/qm-embed-child.js`, idempotent).
3. Collapse whitespace for comparison.
4. Find basename matches under Linefolders and `QuantumMechanics-Learning` (`src/` + `public/`).
5. If normalized bytes match → **equivalent_after_verified_transformation** (categories: embed helper injection, relative path changes; not missing demos).
6. If basename match but content differs → **requires_reconciliation** (possible JS/CSS/educational delta).
7. If no basename match → previously classified unique; most HTML still equivalent via LF `public/` mirror.

Evidence per file: `preservation-decisions.json` → `linefolders_candidates`, `website_candidates`, `evidence[]`.

### Markdown

1. Strip Obsidian `[[wiki]]` links to plain text for compare.
2. Normalize line endings and trailing whitespace (`_normalize_for_compare`).
3. README / `readme.txt` → **archive_only** (except lone `.txt` → manual review).
4. Basename match to LF → equivalence or reconciliation.
5. `MyNotes` / old-notes paths without LF match → **requires_migration_into_linefolders**.

## Task 2 — 768 vs 750 file counts

| Count source | Files |
|--------------|------:|
| `obsidian_backup.py` (all files, no extension filter) | **768** |
| `preservation_audit.py` (extension allow-list only) | **750** indexed |
| Obsidian tree (all files, dirs excl. `.git` etc.) | See `preservation-decisions.json` → `extension_gap` |

**Excluded from SHA audit:** extensions outside the audit allow-list (e.g. `.canvas`, `.zip`, images without matching ext if any). **Excluded directories:** `.obsidian`, `.git`, `node_modules`, … — vault config under `.obsidian` is **obsolete_configuration**, not disposable without review.

**Backup status:** `obsidian-backup-plan.json` records an executed archive (SHA-256 listed). Restoration procedure remains in that file.

## Task 6 — Machine-readable output

- `docs/audit/preservation-decisions.json` — per-file classification + paths + evidence
- Generator `scripts/audit/generate_reconciliation_reports.py` and `docs/audit/staging-merges/` were retired and archived on 2026-12-13 (`C:\Personal\QuantumMechanics\Archive\Repository-Cleanup-20261213T145913Z`).

## Restrictions observed

No changes to Obsidian, Linefolders, published MDX, or `public/`.