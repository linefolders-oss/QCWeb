# Project architecture — Quantum Mechanics Learning

Standalone educational website. **Obsidian is not part of this stack.** Content is authored and built with Astro, Starlight, and standard web assets in this repository.

## Stack

| Layer | Technology | Role |
|-------|------------|------|
| Framework | [Astro](https://astro.build/) 7 | MDX, components; **SSR** for auth (see below) |
| Runtime | [@astrojs/node](https://docs.astro.build/en/guides/integrations-guide/node/) | Node standalone server (`output: 'server'`) |
| Auth | [Supabase Auth](https://supabase.com/docs/guides/auth) + [@supabase/ssr](https://supabase.com/docs/guides/auth/server-side/creating-a-client) | Cookie sessions (no localStorage tokens) |
| Database (app data) | Supabase PostgreSQL | `profiles`, `courses`, `lessons`, `lesson_progress`; RLS |
| Documentation UI | [Starlight](https://starlight.astro.build/) | Sidebar, TOC, search, light/dark themes; **prerendered** lesson HTML |
| Content | Markdown + MDX | Lessons under `src/content/docs/` |
| Math | KaTeX | `remark-math` + `rehype-katex` via `@astrojs/markdown-remark` |
| Interactives | Astro components + HTML/CSS/JS | `src/components/`, optional `public/` |
| Search | Pagefind (Starlight) | Generated on `npm run build` |
| Images | `sharp` | Astro/Starlight image pipeline |

## Directory structure

```
QuantumMechanics-Learning/
├── astro.config.mjs       # Starlight + KaTeX unified processor
├── package.json
├── README.md              # Quick start commands
├── PROJECT-ARCHITECTURE.md
├── public/
│   ├── embed/             # qm-embed-child.js, qm-embed-host.js, qm-embed.css
│   └── basic-mathematics/…/   # Per-lesson images/ and animations/
├── src/
│   ├── components/
│   │   ├── learning/      # Homepage: Continue Learning, paths, course grids
│   │   └── …              # LessonEmbed, interactives
│   ├── lib/
│   │   ├── learning/      # catalog, discover-catalog, sync-catalog, lesson-id, access
│   │   ├── progress/      # repository, dashboard, validation
│   │   ├── supabase/      # server + browser clients, env helper
│   │   └── auth/          # validation, redirects, session helpers
│   ├── middleware.ts      # Supabase session refresh + locals.user
│   ├── pages/             # Auth UI + /api/auth/* (SSR, not prerendered)
│   ├── content/docs/      # Course pages (.md / .mdx)
│   │   ├── index.mdx      # Splash homepage
│   │   ├── basic-mathematics/
│   │   │   ├── essence-linear-algebra/   # 01–16 *.mdx (NN-slug.mdx)
│   │   │   └── sample-lesson.mdx
│   │   └── quantum-mechanics/
│   └── styles/
│       └── custom.css     # Lesson typography, .learning-interactive panels
└── dist/                  # Production output (gitignored recommended)
```

## Global layout (Starlight)

Lessons use Starlight’s three-column shell: **left sidebar** (course nav), **main article** (`.sl-container` capped by `--sl-content-width`), **right “On this page”** TOC (from `72rem` / 1152px viewport width).

Custom overrides live in `src/styles/custom.css` (loaded via Starlight `customCss`):

| Variable / rule | Default (Starlight) | Site value |
|-----------------|---------------------|------------|
| `--sl-content-width` | `45rem` (~720px) | `50rem` → `56rem` (≥72rem) → `62rem` (≥96rem); capped on very wide screens |
| `--sl-content-margin-inline` on `.main-pane` | `auto 0` (large left gutter) | `0` (article starts beside the nav column) |
| `--sl-sidebar-width` | `18.75rem` | `18rem` at desktop |
| `--sl-content-pad-x` | `1rem` / `1.5rem` | `1.25rem` / `1.5rem` |

Breakpoints follow Starlight: `50em` (tablet nav), `72rem` (desktop sidebar + TOC), plus `96rem` / `120rem` for gradual content widening. Splash homepage (`template: splash`) keeps Starlight’s full-width hero rules; doc pages share the variables above. `LessonEmbed` iframes use `width: 100%` within the article column.

## Mathematical rendering

- Inline: `$...$`
- Display: `$$...$$`
- Stylesheet: `katex/dist/katex.min.css` (Starlight `customCss`)
- Config: `markdown.processor: unified({ remarkPlugins: [remarkMath], rehypePlugins: [rehypeKatex] })` in `astro.config.mjs`

## Interactive content

### `LessonEmbed.astro`

Reusable MDX wrapper for legacy HTML demonstrations copied into `public/`.

- Props: `src` (root URL path to `.html`), `title`, optional `minHeight`, optional `openLabel`.
- Renders an iframe with `data-qm-embed`, `?embed=1` on the URL, and a new-tab fallback link.
- Loads `/embed/qm-embed-host.js` once per page (guarded by `__qmEmbedHostInstalled`).
- Uses existing `.learning-interactive` panel styles in `custom.css`.
- **No iframe `sandbox`** — demonstrations need full JS/DOM; same-origin static hosting only.

Example in MDX:

```mdx
import LessonEmbed from '../../../../components/LessonEmbed.astro';

<LessonEmbed
  src="/basic-mathematics/essence-linear-algebra/01-vectors/animations/animation-01.html"
  title="Animation 01 — Coordinates as walking instructions"
  minHeight={560}
/>
```

`LessonEmbed` appends `?embed=1` to the iframe URL — do **not** put a query string in MDX `src`. Verify embeds: `python scripts/verify-lesson-embed-paths.py`.

**Learner-facing convention:** Lessons embed interactives and quizzes with `LessonEmbed` on the built site. Learners use the iframe and the component’s **Open … in a new tab** link if a demo fails to load or needs more space. Lesson prose should **not** tell readers to use Obsidian, VS Code Markdown preview, or empty-frame workarounds; the converter strips those via `scripts/strip_obsolete_embed_instructions.py`.

### Shared embed scripts (`public/embed/`)

| File | Role |
|------|------|
| `qm-embed-child.js` | Included by each animation HTML when `?embed=1` or inside an iframe. Measures layout height, posts `{ type: "qm-embed-height", id, height }` to parent; injects `qm-embed.css`. Inactive on standalone tab opens without `embed=1`. |
| `qm-embed-host.js` | Parent listener: matches `event.source` to `iframe.contentWindow`, resizes matching `data-qm-embed` frames. Copy adds same-origin check on `postMessage`. |
| `qm-embed.css` | Tight embed-mode padding; hides optional chrome markers. |

Interactive HTML must load the shared child script:

```html
<script src="/embed/qm-embed-child.js" defer></script>
```

### Other interactives

1. **`InteractivePhaseDemo.astro`** — native Astro demo (sample QC lesson).
2. **Future quizzes** — can wrap `LessonEmbed` with taller `minHeight` or port to Astro.

## Lesson layout (convention)

**Starlight page:** `src/content/docs/basic-mathematics/essence-linear-algebra/01-vectors.mdx`  
**Images:** `public/basic-mathematics/essence-linear-algebra/01-vectors/images/` — reference as `/basic-mathematics/essence-linear-algebra/01-vectors/images/...`  
**Animations:** `public/basic-mathematics/essence-linear-algebra/01-vectors/animations/` — same URL prefix in `LessonEmbed`.

Repeat this pattern for later chapters: slug folder under `public/...` mirrors the docs slug.

## Development and production

| Command | Purpose |
|---------|---------|
| `npm install` | Install dependencies (Node 22+) |
| `npm run dev` | Dev server — http://localhost:4321 |
| `npm run build` | Static build + Pagefind index → `dist/` |
| `npm run preview` | Serve `dist/` locally |

Stop the dev server with **Ctrl+C**.

## Navigation (Starlight)

Configured in `astro.config.mjs` → `starlight.sidebar`:

- **Home** → `/`
- **Basic Mathematics** → sample lesson + **Essence of Linear Algebra** (overview + migrated chapters)
- **Quantum Mechanics** → course overview, Modules 01–08 (autogenerate per module folder), **Supplementary (beginner path)** (`quantum-mechanics/supplementary/`)

Essence chapters live under `basic-mathematics/essence-linear-algebra/`; Starlight autogenerates the nested sidebar from frontmatter `sidebar.order` (overview `1`, chapters `2`–`17`).

**Quantum mechanics supplementary:** Phase 7 selectively migrated the legacy Old Notes beginner path. Phase 8 added **reference** pages (interactive study guide, archival transcript/PDF map, QC Foundations Part B Deutsch distillate). All live under `src/content/docs/quantum-mechanics/supplementary/` with Starlight group **Supplementary & reference**. Images: `public/quantum-mechanics/supplementary/images/` (Phase 7).

## Content publication (Linefolders-driven)

Lessons are authored in **Linefolders** (`C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics`) and published into this repository by the synchronization engine in `scripts/content_sync/`. The site build and the Render deployment read only committed files in this repository; no external authoring directory is required at build or runtime.

| Command | Purpose |
|---------|---------|
| `npm run sync:content` | Discover, convert and plan Linefolders → `src/content/docs/` + `public/` (dry-run by default) |
| `npm run sync:content -- --dry-run --save-plan <plan.json>` / `--apply --approved-plan <plan.json>` | Reviewed publication (`QM_SYNC_ALLOW_PRODUCTION_APPLY=1`) |
| `npm run sync:learning` | Read-only status (published / unchanged / protected / conflicts) |
| `npm run sync:validate` | Content, embeds, MDX + KaTeX compilation, tests and production build |
| `npm run sync:catalog` | Supabase lesson catalogue (local-only by default) |
| `ContentSync.bat` / `npm run content-sync` | Interactive launcher |

Key state (committed): `existing_content_map.json` and `registered_content_map.json` (lesson ↔ source mapping), `sync_state.json` (ownership and hashes), `sync_resolutions.json` (hash-bound adoptions and shared-asset reconciliations), `navigation_catalog.json` (sidebar labels). New modules (e.g. Module 09) are discovered automatically; see [docs/CONTENT-SYNC-WORKFLOW.md](./docs/CONTENT-SYNC-WORKFLOW.md) and [docs/CONTENT-SYNC-USER-GUIDE.md](./docs/CONTENT-SYNC-USER-GUIDE.md).

Conversion: `markdown_converter.py` (Essence), `qm_converter.py` (QM, Summation, Products), `assets.py` / `asset_sync.py` (HTML patching and asset copies), `mdx_compose.py` (preserves frontmatter and imports). `scripts/strip_obsolete_embed_instructions.py` and `scripts/strip_learner_pdf_txt.py` are imported by the converter.

**Published areas:**

| Area | MDX | Public assets |
|------|-----|---------------|
| Essence of Linear Algebra (16 chapters) | `basic-mathematics/essence-linear-algebra/*.mdx` | `public/basic-mathematics/essence-linear-algebra/<slug>/` |
| Summation / Products | `basic-mathematics/summation.mdx`, `products.mdx` | `public/basic-mathematics/summation/`, `public/basic-mathematics/products/assets/` |
| Quantum mechanics modules 01–08 | `quantum-mechanics/module-0N-*/` | `public/quantum-mechanics/module-0N-*/` (per-lesson or shared `assets/`) |
| Supplementary & reference | `quantum-mechanics/supplementary/` | `public/quantum-mechanics/supplementary/images/` |

Six lessons are intentionally protected (website-managed or incomplete source). The migration record is [docs/audit/FINAL-CONTENT-MIGRATION-REPORT.md](./docs/audit/FINAL-CONTENT-MIGRATION-REPORT.md).

**Learner download policy:** the site does **not** publish lecture slide PDFs or transcript `.txt` files; MDX lessons and embedded HTML are canonical.

## Public assets

Interactive lessons depend on files under `public/`, which **must be committed** (the build does not regenerate them).

| Area | Commit under `public/` |
|------|-------------------------|
| Shared iframe resize | `embed/qm-embed-child.js`, `qm-embed-host.js`, `qm-embed.css` |
| Essence of Linear Algebra | `basic-mathematics/essence-linear-algebra/<chapter>/images/`, `…/animations/` |
| Summation / Products | `basic-mathematics/summation/*.html`, `basic-mathematics/products/assets/` |
| Quantum Mechanics | `quantum-mechanics/module-0*/` (HTML, images, per-lesson `assets/`) |

### Embed URL convention

- MDX `LessonEmbed` **`src`** is a **root-relative path without query string** (e.g. `/basic-mathematics/essence-linear-algebra/01-vectors/animations/animation-01.html`).
- `LessonEmbed.astro` appends `?embed=1` for iframe height reporting via `qm-embed-child.js`.
- Copied HTML references `<script src="/embed/qm-embed-child.js" defer></script>` (patched by `assets.copy_and_patch_html()`).

### Verification

```bash
python scripts/verify-lesson-embed-paths.py
node scripts/audit/compile_mdx_check.mjs src/content/docs
npm run build
python scripts/verify-dist-embed-assets.py
```

## Learning platform homepage (Phase 1)

The splash page `src/content/docs/index.mdx` is the **course discovery** entry:

| Section | Implementation |
|---------|----------------|
| Hero | Starlight splash `hero`: three actions — Explore Courses (`#courses`), Browse Learning Paths (`#learning-paths`), Quantum Mechanics Overview (`/quantum-mechanics/`) |
| Continue Learning | `HomeContinueLearning.astro` — fetches `/api/learning/recent` when signed in |
| Learning paths | `LearningPathsGrid.astro` + `LEARNING_PATHS` in `src/lib/learning/catalog.ts` (four curated paths, real hrefs) |
| Course discovery | `CourseDiscoveryGrid.astro` + `COURSES` — Basic Mathematics as **recommended** foundation, not mandatory |
| Platform features | Starlight `CardGrid` |

Styles: `src/styles/custom.css` (`.qm-home`, path/course grids, Continue panel). Reuses Starlight theme tokens.

**Not in Phase 1:** authentication, Supabase client, Razorpay, localStorage progress, premium badges, or hiding lessons.

See [LEARNING-PLATFORM-ROADMAP.md](./LEARNING-PLATFORM-ROADMAP.md) for phased delivery.

## Lesson identifiers and catalogue (Phase 3)

- **Stable lesson ID:** Starlight content slug (e.g. `quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a`) via `pathnameToLessonId` / `lessonIdToUrl` in `src/lib/learning/lesson-id.ts`. Stored as `lessons.id` in PostgreSQL.
- **Trackable pages:** discovered from `src/content/docs/` by `discover-catalog.ts`; excludes indexes/hubs (`isLessonIndexPath`), splash `index`, and `basic-mathematics/sample-lesson` (`isTrackableLessonId`). Optional `learning.trackProgress: false` in frontmatter.
- **Course relationships:** `courseSlugForLessonId` maps to `courses.slug`; lesson counts on the homepage come from discovery (not hardcoded).
- **Sync:** `npm run sync:catalog` (service role) upserts catalogue; archives missing lessons without deleting progress.
- **Access (future premium):** types in `src/lib/learning/access.ts` — not enforced in Phase 3.

### Progress APIs and UI

| Piece | Location |
|-------|----------|
| Visit + completion | `src/pages/api/learning/*` |
| Data access | `src/lib/progress/repository.ts`, `dashboard.ts` |
| Lesson UI | `LessonProgressPanel.astro` via Starlight `PageTitle` override |
| Account dashboard | `src/pages/account.astro` (SSR) |
| Homepage resume list | `HomeContinueLearning.astro` (client fetch) |

See `supabase/README.md` for migrations, RLS, and sync instructions.

## Supabase authentication (Phase 2 — implemented)

### Deployment mode change (Phase 2)

| Before | After |
|--------|--------|
| `output: 'static'` | `output: 'server'` + `@astrojs/node` (`mode: 'standalone'`) |
| Static `dist/` only | Prerendered lesson HTML under `dist/client/` + Node server `dist/server/entry.mjs` |
| No cookies / sessions | Supabase SSR cookies on auth + API routes |

Starlight **lesson routes remain prerendered** at build time. Auth pages, `/account/`, and `/api/auth/*` use `export const prerender = false` and run on the server per request.

**Hosting:** Use a **Node-compatible** platform (or run `node dist/server/entry.mjs` behind a reverse proxy). Set `PUBLIC_SUPABASE_URL` and `PUBLIC_SUPABASE_PUBLISHABLE_KEY` in the host environment (and locally in `.env`). Do **not** commit `.env`. PostgreSQL direct URLs and **service-role** keys are not used by the Astro app in this phase.

### Environment variables

| Variable | Scope | Purpose |
|----------|--------|---------|
| `PUBLIC_SUPABASE_URL` | Client + server | Supabase project URL |
| `PUBLIC_SUPABASE_PUBLISHABLE_KEY` | Client + server | Publishable (anon-equivalent) key |

Copy `.env.example` → `.env` for local dev. Rebuild when changing `PUBLIC_*` values so Vite embeds them in server bundles, or export the same variables when starting the Node process in production.

### Architecture

| Piece | Location |
|-------|----------|
| Server client | `src/lib/supabase/server.ts` — `createServerClient` with `getAll` / `setAll` + cache headers |
| Browser client | `src/lib/supabase/browser.ts` — `createBrowserClient` (singleton) |
| Middleware | `src/middleware.ts` — `getUser()`, sets `locals.user` / `locals.emailVerified`; skips if env missing (build-time prerender safety) |
| Auth UI | `src/pages/login.astro`, `register.astro`, `account.astro`, `src/pages/auth/*` |
| Auth API | `src/pages/api/auth/*` — register, login, logout, me, forgot/reset password, resend verification |
| Header nav | `src/components/overrides/SocialIcons.astro` + `AuthNav.astro` (fetches `/api/auth/me/` on Starlight pages) |

**Flows:** Registration → email verification link → `/auth/callback/` (`exchangeCodeForSession`) → `/account/`. Login requires verified email (unverified sessions are signed out and sent to `/auth/check-email/`). Password reset → email link → `/auth/reset-password/` (code exchange) → `updateUser({ password })`.

**Security:** Server-side `getUser()` on protected routes; safe redirect helper; generic login/forgot-password errors; RLS on `profiles`; no role columns; no passwords in app tables.

### Database: `public.profiles`

SQL: `supabase/migrations/20251212100000_create_profiles.sql` — apply via Dashboard SQL Editor or CLI (see `supabase/README.md`).

| Column | Notes |
|--------|--------|
| `id` | PK, FK `auth.users(id)` ON DELETE CASCADE |
| `display_name`, `avatar_url` | User-editable fields (update policy) |
| `created_at`, `updated_at` | Defaults + trigger |

Trigger `handle_new_user` inserts a profile on `auth.users` insert using `raw_user_meta_data.display_name` from registration.

### Supabase Dashboard (required for full auth)

1. **Authentication → URL configuration:** add site URL for each environment (e.g. `http://localhost:4321` for local dev).
2. **Redirect URLs:** allow `http://localhost:4321/auth/callback/**`, `http://localhost:4321/auth/reset-password/**` (and production URLs when known).
3. **Email templates / SMTP:** ensure confirmation and reset emails send (built-in or custom SMTP).
4. Run the **profiles migration** before expecting `account` to load profile rows from PostgreSQL.

## Planned platform features (post–Phase 2)

| Concern | Approach |
|---------|----------|
| Progress | **Phase 3 shipped** — `lesson_progress`, catalogue sync, Continue Learning client fetch |
| Premium access | Entitlements + optional `access` frontmatter; no enforcement yet |
| Payments | Razorpay → webhooks → PostgreSQL (Phase 7+) |
| Admin | Service role APIs only; not exposed to clients |

**User types:** visitors, free registered (verified), premium subscribers (future), administrators (future).

## Deployment

Set `site` in `astro.config.mjs` for canonical URLs and sitemap.

**Production:** build with `PUBLIC_*` env set → `node ./dist/server/entry.mjs` (or `npm run start:production`). Set `HOST=0.0.0.0` and use the platform `PORT` on Render. See [docs/RENDER-DEPLOYMENT.md](./docs/RENDER-DEPLOYMENT.md).

## Design principles

- Professional course layout: readable line length, clear math spacing (`.learning-callout`, `.learning-interactive` in `custom.css`).
- Starlight handles responsive layout and theme switching.
- Keep dependencies minimal; avoid extra doc frameworks (Quartz, MkDocs, etc.).