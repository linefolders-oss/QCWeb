# Content navigation and registration report (Phase 7)

Phase 7 adds **persistent registration** for lessons published after the original 64-entry map, and **dynamic Starlight sidebar** generation from published repository content only.

## Registration architecture

```
Controlled sync apply (CREATE)
    → write MDX + assets
    → register_published_lesson() → registered_content_map.json
    → (optional) generated module index.mdx if missing
```

- **Authoritative historical map:** `existing_content_map.json` (unchanged).
- **New lessons:** `scripts/content_sync/registered_content_map.json` (empty until first reviewed apply).
- Registry updates participate in **transaction rollback** (snapshot restore on failure).

## Registry schema (`qm-registered-content`)

Each entry includes: `slug` / `lesson_id`, area, module/chapter, role, titles, source paths, `destination_mdx`, `destination_assets`, `conversion_profile`, `ownership_classification`, `sidebar_order`, relative paths only.

**Git policy:** commit `registered_content_map.json` after successful reviewed publications; keep empty array until then.

## Navigation architecture

`src/lib/navigation/build-starlight-sidebar.ts`:

- Reads **`src/content/docs`** only (no Linefolders/Obsidian at build time).
- Discovers `quantum-mechanics/module-*` directories with at least one non-index lesson file.
- **Numeric sort** by module prefix (`01` … `10` not lexicographic).
- **Labels:** `navigation_catalog.json` for modules 01–08 (preserves exact legacy labels); registered `module_title` for future modules; slug fallback otherwise.
- **Excludes** unpublished modules (e.g. Module 09 — no lesson MDX on site).
- Essence autogenerate, summation/products links unchanged.

`astro.config.mjs` uses `sidebar: buildStarlightSidebar()`.

## Ordering

1. `sidebar.order` in frontmatter (existing lessons).
2. Numeric prefix in source folder on **new** publishes (`infer_sidebar_order`).
3. Starlight autogenerate + frontmatter for practice/solution pages (unchanged).

## Module indexes

On **CREATE** only, if a module directory has no `index.md`/`index.mdx`, a minimal **auto index** is written with `learning.trackProgress: false`. Existing indexes (e.g. Module 01) are **never overwritten**.

## Catalogue compatibility

`discover-catalog.ts` unchanged: scans published docs; **64 trackable lessons** on the real site. New registered lessons appear automatically once MDX exists. No Supabase changes (Phase 8).

## Diagnostics

```cmd
python scripts/sync-content.py --navigation-report
python scripts/sync-content.py --navigation-report --json
```

## Real site validation

| Check | Result |
|-------|--------|
| Modules 01–08 in sidebar | Yes (same labels) |
| Module 09 | Absent |
| Essence chapters 01–16 | Autogenerate unchanged |
| Trackable lesson IDs | 64 unchanged |
| Production MDX/public | Unchanged (no production apply) |
| `registered_content_map.json` | 0 entries |

## Tests

| Suite | Result |
|-------|--------|
| Python | **81** passed |
| Vitest | **18** passed (incl. sidebar + catalogue) |
| `npm run build` | Success |

## Beginner workflow (after reviewed apply)

1. Add Markdown + assets in Linefolders.
2. Preview: `preview-content-migration.py` / `preview-content-assets.py`.
3. Dry-run: `sync-content.py --module NN`.
4. Reviewed apply to site (isolated or production with explicit authorization).
5. **Sidebar updates on next build** — no `astro.config.mjs` edits.
6. Optional: commit updated `registered_content_map.json`.

## Deferred

- Supabase `sync:catalog` (Phase 8)
- Watch mode / unified npm sync (Phase 9)
- Browser automation for iframe resize (manual procedure unchanged)