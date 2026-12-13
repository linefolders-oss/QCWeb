# Content synchronization — user guide

This guide is for day-to-day authoring in **Linefolders**. You do not need to edit Python code to publish lessons.

## Where to work

**Authoring root (permanent):**

`C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics`

| Folder | Use for |
|--------|---------|
| `ClassNotes/` | Quantum mechanics modules (`01 …`, `10 …`, future modules) |
| `BasicMaths/` | Summation, products, Essence of linear algebra |
| `MyNotes/` | Supplementary / beginner notes |
| `embed/` | Shared embed scripts (with the website `public/embed/` helpers) |

**Website (published copy):** `QuantumMechanics-Learning` — updated only through reviewed synchronization.

## Organize a new module

1. Create `ClassNotes/10 Your Module Title/`.
2. Add lesson folders such as `01 Lesson Name/`.
3. Put primary notes in `notes/lecture-notes.md` (or another supported pattern — see `CONTENT-SYNC-WORKFLOW.md`).
4. Put interactives in `animations/` or `assets/` and images in `images/`.

## Organize a new Essence chapter

1. Create `BasicMaths/Essence of linear algebra/17-Your Chapter/notes/lecture-notes.md`.
2. Add assets beside the lesson folder as you do for modules.

## Reference HTML and images from Markdown

- Use relative paths from the note file to `animations/`, `assets/`, or `images/`.
- The converter rewrites these for `LessonEmbed` and public URLs during synchronization.

## Daily commands

```cmd
cd C:\Personal\QuantumMechanics\QuantumMechanics-Learning

npm run sync:content
npm run sync:learning
```

Optional preview while you edit:

```cmd
npm run sync:content -- --watch --debounce-ms 1000
```

Watch mode **never** publishes by itself.

## Review and apply changes

1. Dry-run and save a plan:

```cmd
npm run sync:content -- --dry-run --save-plan C:\Temp\qm-content-plan.json
```

2. Open the JSON and the console report; resolve conflicts first.
3. Apply on the real website only after review:

```cmd
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --apply --approved-plan C:\Temp\qm-content-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
```

For a single module:

```cmd
npm run sync:content -- --module 10 --dry-run --save-plan C:\Temp\qm-m10-plan.json
```

## Protected historical lessons

Many existing lessons are **divergent protected**: the site MDX differs from Linefolders (often due to Obsidian-era migration). Synchronization will **not** overwrite them until you add a **hash-bound resolution** in `scripts/content_sync/sync_resolutions.json` after reading `docs/audit/lesson-ownership.json`.

## Conflicts

If you edit MDX on the website and change Linefolders source, the planner reports a **conflict**. Fix by choosing one side, merging in Linefolders, or recording a reviewed resolution — never use a global force flag.

## Validate before deploy

```cmd
npm run sync:validate
npm run build
npm run dev
```

Repository-only (no Linefolders machine):

```cmd
npm run sync:validate -- --repo-only
```

## Deploy and catalogue (separate steps)

1. Apply reviewed content locally → commit MDX, `public/`, registry, and state.
2. Deploy via your existing Render workflow.
3. Verify routes on the live site.
4. Local catalogue check:

```cmd
npm run sync:catalog -- --local-only
```

5. Database plan (when authorized):

```cmd
npm run sync:catalog -- --dry-run --save-plan C:\Temp\qm-catalog-plan.json
set QM_CATALOG_ALLOW_PRODUCTION_APPLY=1
npm run sync:catalog -- --apply --approved-plan C:\Temp\qm-catalog-plan.json
set QM_CATALOG_ALLOW_PRODUCTION_APPLY=
```

Catalogue apply never runs automatically after content apply.

## Recovery after a failed apply

- Check `scripts/content_sync/sync_journal.json` and `.sync_backups/` under the website root.
- Re-run dry-run; do not reuse an old approved plan if hashes changed.
- Registry and state roll back together when apply fails mid-flight (see Phase 10 tests).

## Obsidian

Obsidian is **not** part of this workflow. Author in Linefolders only. See `docs/OBSIDIAN-RETIREMENT-REPORT.md` before deleting anything.