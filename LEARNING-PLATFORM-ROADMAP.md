# Learning platform roadmap

Freemium subscription learning platform built on the existing Astro + Starlight site. This document separates **completed** work from **planned** phases.

**Permanent stack (target):** Astro SSR/API routes, Supabase Auth, Supabase PostgreSQL, Razorpay Subscriptions, Node-compatible hosting.

---

## 1. Homepage and learning discovery — **Phase 1 (completed)**

| Item | Status |
|------|--------|
| Splash homepage: hero, Continue Learning, learning paths, course cards, platform features | Done |
| Multiple entry points (not “Basic Mathematics only”) | Done |
| `src/lib/learning/catalog.ts` — courses, paths, lesson counts | Done |
| `src/components/learning/*` — homepage sections | Done |
| `src/lib/learning/lesson-id.ts` — stable pathname IDs for future progress | Done |
| `src/lib/learning/access.ts` — types for future `free` / `premium` frontmatter | Done |
| Persistent progress, auth, paywall | **Not in Phase 1** |

---

## 2. Supabase project setup — **partial (Phase 2)**

| Item | Status |
|------|--------|
| Project URL + publishable key via `.env` (not committed) | Done locally |
| `.env.example`, `.gitignore` for secrets | Done |
| Staging vs production split | Planned |
| Service-role key for admin jobs | Planned (not used in app yet) |

The Astro app uses **publishable key + Auth API only** in Phase 2 — not a direct PostgreSQL connection string in source.

---

## 3. Supabase Auth integration — **Phase 2 (completed)**

| Item | Status |
|------|--------|
| Email/password register, login, logout | Done |
| Email verification + resend | Done (requires Dashboard URL + email config to test end-to-end) |
| Password recovery + reset | Done |
| `/account/` server protection + verified-email gate | Done |
| Header Login / Register vs Account / Logout | Done (`AuthNav`) |
| `@astrojs/node` + `output: 'server'` | Done |
| Premium / Razorpay / paywall | **Not in Phase 2** |

Future: OAuth providers; admin role assignment via service role (not user-updatable columns).

---

## 4. PostgreSQL schema and migrations — **partial (Phase 3)**

| Table | Status |
|-------|--------|
| `profiles` | Migration in repo; apply in Dashboard (Phase 2) |
| `courses`, `lessons`, `lesson_progress` | Migration `20251212210000_learning_progress.sql`; **apply in Dashboard** then `npm run sync:catalog` |

Remaining (later phases):

| Table | Purpose |
|-------|---------|
| `subscriptions` | Razorpay subscription id, status, current period end |
| `entitlements` | Denormalized premium flag or join to active subscription |

**Row Level Security:** implemented for `profiles`, `courses`, `lessons`, `lesson_progress` (see `supabase/README.md`). Catalogue sync uses service role server-side only.

---

## 5. PostgreSQL-backed learning progress — **Phase 3 (completed in repo)**

| Item | Status |
|------|--------|
| Content discovery (`discover-catalog.ts`) — single source of truth | Done |
| `npm run sync:catalog` — idempotent Supabase upsert + archive | Done |
| Visit recording on trackable lesson load (authenticated) | Done |
| Mark complete / incomplete on lesson pages | Done |
| `/account/` dashboard from PostgreSQL | Done |
| Continue Learning (client fetch `/api/learning/recent`) | Done |
| Stable lesson ids (`lesson-id.ts` + DB `lessons.id`) | Done |
| Premium / paywall | **Not in Phase 3** |

Archived lessons: removed from active totals; historical `lesson_progress` retained.

---

## 6. Free and premium access classification — **planned**

- Add optional frontmatter on MDX lessons, e.g. `access: free | premium` (see `src/lib/learning/access.ts`).
- Do **not** classify existing lessons until product rules are agreed.
- Sync or validate `lesson_id` from `lesson-id.ts` (`pathname` without trailing slash) into `lessons` table.
- Until enforcement ships, all published pages remain publicly static-built as today.

---

## 7. Subscription and entitlement management — **planned**

- Razorpay Subscriptions: create plan, subscribe, webhooks for `activated`, `charged`, `cancelled`, `halted`.
- Astro webhook endpoint (service role) updates `subscriptions` / `entitlements`.
- Homepage and lesson gates consult entitlement server-side before SSR or API response.

---

## 8. Razorpay integration — **planned**

- Server-side order/subscription creation with secret key.
- Client checkout script only for session token / checkout id from API.
- Webhook signature verification.
- No placeholder keys in repository.

---

## 9. Premium content protection — **planned**

- Static prerender may remain for `free` lessons; `premium` lessons may use SSR + redirect or partial static with server gate (decision at SSR adapter rollout).
- Embeds and assets: same-origin; avoid leaking premium HTML in public `dist` if paywalled (may require splitting build or on-demand routes).
- RLS ensures user progress and billing data are never exposed to other users.

---

## 10. Production deployment and security testing — **planned**

- Enable Astro SSR adapter on Node-compatible host (document impact before change from current static `output`).
- Environment variables: Supabase URL, anon key, service role, Razorpay secrets.
- Security checklist: RLS policies tested, webhook replay protection, CSP for embeds, session cookie flags.
- Regression: `npm run build`, embed path verification, payment sandbox E2E.

---

## Related documentation

- [PROJECT-ARCHITECTURE.md](./PROJECT-ARCHITECTURE.md) — stack, layout, **learning platform** and future Supabase sections.
- [docs/audit/FINAL-CONTENT-MIGRATION-REPORT.md](./docs/audit/FINAL-CONTENT-MIGRATION-REPORT.md) — legacy content migration (complete); unrelated to billing.