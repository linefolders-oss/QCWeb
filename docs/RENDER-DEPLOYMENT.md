# Deploying Quantum Mechanics Learning on Render

This guide prepares and operates a **Render Node web service** for the existing Astro + Starlight site. It does not replace Supabase: authentication and PostgreSQL stay on your Supabase project.

## What runs where

| Component | Host |
|-----------|------|
| Web app (HTML, APIs, SSR auth routes) | **Render** — `@astrojs/node` standalone server |
| Prerendered lesson pages + `public/` assets | Built into `dist/client/` and served by the Node app |
| Auth, users, `profiles`, progress, catalogue tables | **Supabase** (Auth + PostgreSQL) |
| Catalogue sync (`npm run sync:catalog`) | **Your machine** (or CI), not during Render build |

Render does **not** need a Postgres add-on if you already use Supabase.

---

## Prerequisites

- Node.js **22+** (match local development).
- A **GitHub** (or GitLab) repository containing this project (secrets not committed).
- A **Supabase** project with:
  - Phase 2 `profiles` migration applied.
  - Phase 3 `courses` / `lessons` / `lesson_progress` migration applied.
  - Catalogue populated via `npm run sync:catalog` (run locally).
- Render account.

---

## Verified production commands

From this repository after `npm ci`:

| Step | Command |
|------|---------|
| **Build** | `npm ci && npm run build` |
| **Start** | `node ./dist/server/entry.mjs` |

Equivalent npm script (optional): `npm run start:production`

The server entry file is **`dist/server/entry.mjs`**. Static assets (lessons, embeds, Pagefind) are under **`dist/client/`**.

`@astrojs/node` reads:

- **`PORT`** — set automatically on Render; do not hardcode `4321` in production.
- **`HOST`** — set to `0.0.0.0` on Render (see `render.yaml`).

Local development is unchanged: **`npm run dev`** (default port 4321).

---

## Environment variables

Configure these in the **Render Dashboard → your service → Environment**.

| Variable | Secret? | Build | Runtime | Purpose |
|----------|---------|-------|---------|---------|
| `PUBLIC_SUPABASE_URL` | No (public) | **Yes** | **Yes** | Supabase project URL; inlined in client bundles at build |
| `PUBLIC_SUPABASE_PUBLISHABLE_KEY` | No (public) | **Yes** | **Yes** | Supabase publishable key; safe for browser + SSR |
| `NODE_ENV` | No | Optional | **Yes** | `production` on Render |
| `HOST` | No | No | **Yes** | `0.0.0.0` so Render can route traffic |
| `PORT` | No | No | **Yes** | Provided by Render automatically |
| `SUPABASE_SERVICE_ROLE_KEY` | **Yes** | **No** | **No** | **Do not add to Render web service** |

### Service-role key (important)

`SUPABASE_SERVICE_ROLE_KEY` is only used by:

- `scripts/sync-learning-catalog.ts` (via `src/lib/supabase/admin.ts`)

It is **not** imported by the web server, auth APIs, or lesson progress APIs. Keep it in local `.env` when you run `npm run sync:catalog`. **Never** prefix it with `PUBLIC_` and never commit it.

### Placeholders

Copy **`.env.example`** to **`.env`** locally. Use the same **names** on Render; paste real values only in the dashboard.

---

## Git and secrets

- **`.env`** is listed in **`.gitignore`** and must not be committed.
- **`.env.example`** uses placeholders only and is safe to commit.
- Do not commit `dist/`, `node_modules/`, or `.astro/`.

If `.env` was ever committed to git history, rotate keys in Supabase and purge history separately (out of scope for this doc).

---

## Option A — Deploy from `render.yaml` (Blueprint)

1. Push the repository to GitHub (without `.env`).
2. In Render: **New → Blueprint** and connect the repo.
3. Render reads **`render.yaml`** at the repo root.
4. When prompted, set **`PUBLIC_SUPABASE_URL`** and **`PUBLIC_SUPABASE_PUBLISHABLE_KEY`** (`sync: false` means you enter values in the UI).
5. Deploy.

## Option B — Manual web service

1. **New → Web Service** → connect repository.
2. **Runtime:** Node.
3. **Build command:** `npm ci && npm run build`
4. **Start command:** `node ./dist/server/entry.mjs`
5. **Health check path:** `/api/health/`
6. **Environment:** `NODE_ENV=production`, `HOST=0.0.0.0`, plus the two `PUBLIC_SUPABASE_*` variables.
7. Deploy.

---

## Supabase configuration (after you know the production URL)

Let `https://YOUR-SERVICE.onrender.com` be your Render URL.

### Authentication → URL configuration

- **Site URL:** production URL (e.g. `https://YOUR-SERVICE.onrender.com`) for production; you can keep using localhost for local dev by adding redirect URLs (below).
- **Redirect URLs** — include **both** development and production:

```
http://localhost:4321/auth/callback/**
http://localhost:4321/auth/reset-password/**
https://YOUR-SERVICE.onrender.com/auth/callback/**
https://YOUR-SERVICE.onrender.com/auth/reset-password/**
```

The app builds callback URLs from the **current request origin** (`authCallbackUrl` / `getOrigin` in `src/lib/auth/redirect.ts`), so Supabase must allow each origin you use.

### Email

Ensure confirmation and password-reset emails are configured (SMTP or Supabase defaults).

### Database

Migrations and catalogue sync are **not** run on Render. Apply SQL in Supabase SQL Editor; run `npm run sync:catalog` locally when content changes.

---

## First deployment checklist

1. Render build succeeds.
2. Open `https://YOUR-SERVICE.onrender.com/api/health/` → `{"status":"ok"}`.
3. Homepage loads; open a lesson with an interactive embed.
4. Register → verify email → login → open a lesson → mark complete → check **Account**.
5. Password reset flow end-to-end.

---

## Catalogue synchronization (manual)

When you add or change trackable lessons:

```bash
# Local machine — requires .env with PUBLIC_SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY
npm run sync:catalog
```

This is **not** part of `npm run build` and is **not** configured in Render’s build command.

---

## Verification scripts (local / CI)

After `npm run build`:

```bash
python scripts/verify-lesson-embed-paths.py
python scripts/verify-dist-embed-assets.py
```

The dist script searches **`dist/client/`** first (Node SSR layout), then **`dist/`** for static exports.

---

## Logs and common problems

| Symptom | Things to check |
|---------|------------------|
| Build fails on missing env | Set `PUBLIC_SUPABASE_*` on Render **before** build (needed for Vite). |
| 500 on login/register | Publishable key and URL correct; migrations applied. |
| Email link goes to wrong host | Supabase redirect URLs; email link uses Site URL + allowed redirects. |
| Progress always empty | Phase 3 migration + `npm run sync:catalog` run against same Supabase project. |
| Embeds 404 | `public/` committed or reproduced; run embed verification scripts after build. |
| Cold start / slow first request | Render free tier spins down after inactivity; first hit may take tens of seconds. |

Inspect **Render → Logs** for build and runtime errors. Do not log secret values.

---

## Render free tier limitations

- Services **sleep** after idle time; wake-up adds latency.
- Not a guarantee for high-traffic or commercial SLAs.
- Bandwidth and build minutes have plan limits—review [Render pricing](https://render.com/pricing).

---

## Keeping local development working

- Use **`.env`** locally (UTF-8 **without BOM**).
- **`npm run dev`** — no `HOST`/`PORT` override required.
- Keep localhost entries in Supabase redirect URLs alongside production URLs.

---

## Future phases (not deployed yet)

Phase 4 (premium access) and Phase 5 (Razorpay) are **not** part of this deployment. The current split (Render app + Supabase data + no service role on the web tier) is compatible with adding entitlement checks and payment webhooks later via new server routes and Supabase tables.