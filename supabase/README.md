# Supabase database migrations

## Apply migrations (required)

Run in order in the [Supabase Dashboard](https://supabase.com/dashboard) → **SQL Editor** (or use `supabase db push` with the CLI linked to your project):

1. `migrations/20251212100000_create_profiles.sql` — **Phase 2** (if not already applied)
2. `migrations/20251212210000_learning_progress.sql` — **Phase 3** courses, lessons, `lesson_progress`, RLS

Do **not** assume migrations ran because the files exist in git. Confirm tables in **Table Editor** after running SQL.

## Phase 3: sync lesson catalogue

After the Phase 3 migration:

1. Add `SUPABASE_SERVICE_ROLE_KEY` to your local `.env` (see `.env.example`). Use the service-role key from **Project Settings → API** — never commit it or expose it client-side.
2. Run:

```bash
npm run sync:catalog
```

This scans `src/content/docs/`, discovers trackable lessons (same rules as the website), upserts `courses` and `lessons`, and **archives** DB lessons that no longer exist in content (progress rows are kept).

Safe to run repeatedly (idempotent upserts; no duplicate lessons).

### Adding or moving lessons

1. Add or edit `.md` / `.mdx` under `src/content/docs/` with normal Starlight frontmatter (`title`, optional `sidebar.order`).
2. Optional frontmatter to override discovery:
   ```yaml
   learning:
     trackProgress: false   # exclude reference-only pages
     courseId: supplementary
   ```
3. Run `npm run sync:catalog` before expecting progress APIs to accept the new lesson id.

Stable identity is the content slug path (e.g. `quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a`). Renaming folders/files changes the id — use a deliberate SQL/content migration if you must remap progress.

### RLS summary (Phase 3)

| Table | anon | authenticated |
|-------|------|----------------|
| `courses` | read | read |
| `lessons` | read `active` only | read all (includes archived for history) |
| `lesson_progress` | none | select/insert/update **own rows only** (`auth.uid() = user_id`) |

Manual RLS verification (recommended): create two test users, insert progress as user A, confirm user B cannot read or update user A's rows via the SQL editor **with** `set request.jwt.claims` / Supabase client as user B.

## What the profiles migration creates

- `public.profiles` keyed to `auth.users(id)`
- Trigger `on_auth_user_created` on signup
- RLS: users can **select** and **update** only their own row

## What the learning progress migration creates

- `public.courses` — three course rows synced from site metadata
- `public.lessons` — one row per trackable lesson (`id` = stable slug path)
- `public.lesson_progress` — per-user visit and completion data
- Unique `(user_id, lesson_id)` on progress
- Indexes on `lessons(course_id, sort_order)`, `lesson_progress(user_id, last_accessed_at desc)`

## API endpoints (Astro, authenticated unless noted)

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/api/learning/visit/` | Record first/last visit for current user |
| `GET` | `/api/learning/progress/?lessonId=` | Progress for one lesson or all |
| `PATCH` | `/api/learning/progress/` | Mark complete / incomplete |
| `GET` | `/api/learning/dashboard/` | Account dashboard aggregates |
| `GET` | `/api/learning/recent/?limit=` | Recent lessons (homepage) |

## Testing

```bash
npm test
```

Unit tests cover discovery, lesson ids, and dashboard rules. RLS requires manual verification against your Supabase project (see above).

Do **not** run destructive SQL against production without a backup.