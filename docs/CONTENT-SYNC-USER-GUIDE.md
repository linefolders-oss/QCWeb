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

## Using the Interactive Content Synchronization Launcher

Double-click **`ContentSync.bat`** in the website repository root (`QuantumMechanics-Learning`), or run:

```cmd
cd C:\Personal\QuantumMechanics\QuantumMechanics-Learning
ContentSync.bat
```

The menu runs the same `npm run sync:*` workflows you would type by hand, including reviewed **approved-plan** publication, catalogue safeguards, and baseline initialization prompts. Saved plans are written under `.local/content-sync-plans/` (ignored by Git).

**Recommended daily workflow**

1. Option **12** — start the website and a **preview-only** content watcher in two terminals.
2. Edit lessons in Linefolders.
3. Option **1** or **3** — preview all changes or read the status summary.
4. Option **7** — dry-run, save a plan, confirm, and apply when ready (same scope for plan and apply).
5. Option **8** — quick validation before you commit or deploy.

Use option **15** for Supabase catalogue apply only after content is deployed and verified; it is separate from content publication.

## Daily commands

```cmd
cd C:\Personal\QuantumMechanics\QuantumMechanics-Learning

npm run sync:content
npm run sync:learning
```

Or use **ContentSync.bat** instead of memorizing these commands.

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

Many existing lessons are **divergent protected**: the site MDX differs from Linefolders (often due to Obsidian-era migration). Synchronization will **not** overwrite them until you add a **hash-bound** `adopt_source` resolution in `scripts/content_sync/sync_resolutions.json` and complete a reviewed **`--dry-run --save-plan`** / **`--apply --approved-plan`** cycle.

After a successful adoption, the lesson becomes **`source_managed`** in `sync_state.json` (with an `adoption_resolution_digest`). **You do not edit resolution hashes for normal Linefolders updates** — only for a new reviewed adoption if ownership policy changes. See `docs/audit/PILOT-SYNCHRONIZATION-FIX-REPORT.md`.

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
set QM_DEPLOYMENT_BASE_URL=https://YOUR-SERVICE.onrender.com
npm run sync:catalog -- --dry-run --verify-deployment --save-plan C:\Temp\qm-catalog-plan.json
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