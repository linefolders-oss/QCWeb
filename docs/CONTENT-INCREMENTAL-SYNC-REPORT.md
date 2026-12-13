# Incremental content synchronization report (Phase 6)

Phase 6 adds **persistent hashes**, **conservative baseline adoption**, **incremental planning**, **explicit conflict resolution**, and a **controlled apply executor**. Default CLI behaviour is **dry-run**. **Production MDX/public were not modified** during implementation testing.

## Architecture

```
existing_content_map.json  +  discovery (new candidates)
        │
        ▼
sync_baseline.py  ──► initial lesson classifications + hashes  ──► sync_state.json
        │
        ▼
sync_planner.py  ──► SyncPlan (CREATE/UPDATE/SKIP/PROTECTED/CONFLICT)
        │              ▲ asset_preview / validation (Phase 5)
        │
        ├── sync_resolutions.json (hash-bound approvals)
        │
        ▼
sync_executor.py  ──► journal, backups, rollback  (apply only; production blocked without QM_SYNC_ALLOW_PRODUCTION_APPLY=1)
```

## State policy

| File | Purpose | Git |
|------|---------|-----|
| `scripts/content_sync/sync_state.json` | Published hashes and classifications | **Commit after `--init-baseline --apply`** on each machine/branch |
| `scripts/content_sync/sync_resolutions.json` | Explicit conflict decisions | Commit when resolutions are agreed |
| `scripts/content_sync/sync_journal.json` | Last apply rollback metadata | Do not commit (local) |
| `scripts/content_sync/.sync.lock` | Inter-process lock | Ignored |

State uses **relative paths only**; schema version `1`; corrupted files raise `SyncStateError` (no silent reset).

## Reference issues (Phase 5 → 6)

**31 / 31 resolved** generically (no Linefolders edits):

| Issue | Count | Fix |
|-------|------:|-----|
| `missing_asset` (module 04 `/assets/assets/`) | 21 | `public_url_for_embed_path()` in `qm_converter.py` |
| `workspace_absolute_path` false positives (TeX `T:\mathbb`) | 10 | Stricter `WORKSPACE_PATH_RE` in `asset_validation.py` |

`preview-content-assets.py --all` now reports **`publication_ready: true`** and **0 invalid references**.

## Baseline dry-run (64 trackable lessons)

| Classification | Count |
|----------------|------:|
| divergent_protected | 49 |
| empty_source | 9 |
| website_managed | 3 |
| partial_source | 2 |
| transcript_reference_only | 1 |
| equivalent_source_managed | 0 |

Body-only equality is rare; frontmatter/imports/components differ on most lessons → **conservative protection**.

## Hash rules (summary)

| Source Δ | Dest Δ | Action |
|---------|--------|--------|
| No | No | Skip |
| Yes | No | Update if source-managed |
| No | Yes | Conflict — protect website |
| Yes | Yes | Conflict unless prepared hash matches dest or approved resolution |

Converter/mapping fingerprint change invalidates cached skip decisions.

## Commands

```cmd
python scripts/sync-content.py
python scripts/sync-content.py --dry-run --all
python scripts/sync-content.py --init-baseline --dry-run
python scripts/sync-content.py --init-baseline --apply
python scripts/sync-content.py --report
python scripts/sync-content.py --conflicts-only --all
python scripts/sync-content.py --module 10 --apply
```

| Exit | Meaning |
|------|---------|
| 0 | Success |
| 2 | Blocking plan issues |
| 3 | Production apply blocked / apply error |
| 4 | Not publication-ready (asset validation) |

**Production content apply:** requires `QM_SYNC_ALLOW_PRODUCTION_APPLY=1` and explicit review. Legacy migrators remain blocked by `write_guard.py`.

## Dry-run performance (this machine)

| Operation | Time |
|-----------|------:|
| `--all` plan (with warm state) | ~0.4–4.6 s |
| Initial baseline scan | ~5 s |
| Repeated unchanged plan | ~0.4 s (no writes) |

## Browser validation

No Playwright in repo. **Manual procedure:** stage assets with `--stage-output`, serve `public/` locally, open staged HTML with `?embed=1`, confirm iframe height via host/child protocol. Staged HTML must include `/embed/qm-embed-child.js`.

## Tests

- **77** Python tests (71 preserved + 6 Phase 6)
- Isolated fixture: module 10 lesson discover → plan → apply to temp site → re-sync
- **14** application tests; build/embed verification unchanged

## Remaining blockers before first production sync

1. Run `--init-baseline --apply` and commit `sync_state.json` when ready.
2. Review **49 divergent_protected** lessons; add `sync_resolutions.json` entries only where Linefolders should replace site body.
3. First production apply: `--dry-run --save-plan`, then `QM_SYNC_ALLOW_PRODUCTION_APPLY=1` with `--apply --approved-plan` after human review.
4. New lessons need `existing_content_map.json` update (Phase 7+) or discovery-only CREATE path with map entry follow-up.
5. Manual browser check for new/changed HTML demos.

## Daily workflow (beginner)

1. Edit Markdown and assets in Linefolders.
2. `python scripts/preview-content-migration.py --module NN`
3. `python scripts/preview-content-assets.py --module NN`
4. `python scripts/sync-content.py --module NN` (dry-run)
5. Resolve conflicts via `sync_resolutions.json` if needed.
6. `python scripts/sync-content.py --module NN --apply` on reviewed scope (production flag when authorized).
7. `npm run build` and verify embeds locally.