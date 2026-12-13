# Quantum Mechanics Learning

Standalone Astro + Starlight site for mathematics and quantum mechanics lessons. Developed and maintained as a normal web project (Markdown, MDX, components, static assets).

## Prerequisites

- Node.js 22+

## Interactive launcher

Double-click **`ContentSync.bat`** (repository root) for a menu-driven workflow: content preview and apply, validation, dev server, catalogue, and baseline tools. See [docs/CONTENT-SYNC-USER-GUIDE.md](./docs/CONTENT-SYNC-USER-GUIDE.md#using-the-interactive-content-synchronization-launcher).

## Commands

| Command | Action |
|---------|--------|
| `npm install` | Install dependencies |
| `ContentSync.bat` | Interactive content sync menu (Windows) |
| `npm run dev` | Dev server — default http://localhost:4321 |
| `npm run build` | Production build + Pagefind search index |
| `npm run preview` | Preview `dist/` locally |
| `npm run sync:content` | Linefolders → site sync (dry-run by default; needs Python 3) |
| `npm run sync:learning` | Read-only sync status summary |
| `npm run sync:validate` | Validate content, embeds, tests, build (`--quick` / `--repo-only`) |
| `npm run sync:catalog` | Local catalogue manifest / optional Supabase plan |

Authoring source (Linefolders): see [docs/CONTENT-SYNC-WORKFLOW.md](./docs/CONTENT-SYNC-WORKFLOW.md). Production apply requires explicit environment flags and reviewed plan files — not covered in a normal `npm run dev` workflow.

Stop the dev server with **Ctrl+C**.

## Stack

- [Astro](https://astro.build/) 7
- [Starlight](https://starlight.astro.build/) (navigation, search, themes)
- KaTeX via `remark-math`, `rehype-katex`, and `@astrojs/markdown-remark` (`$...$`, `$$...$$`)

## Content layout

| Path | Purpose |
|------|---------|
| `src/content/docs/` | Lessons and course pages (`.md` / `.mdx`) |
| `src/components/` | Reusable interactives and quizzes |
| `public/` | Static HTML, images, and other assets (relative URLs) |

## Interactives

Use Astro components (see `src/components/InteractivePhaseDemo.astro`) or files under `public/`. No special embed host or iframe auto-resize layer.

## Content synchronization

Author in **Linefolders**; publish with `npm run sync:content` (dry-run by default). See [docs/CONTENT-SYNC-USER-GUIDE.md](./docs/CONTENT-SYNC-USER-GUIDE.md) and [docs/CONTENT-SYNC-WORKFLOW.md](./docs/CONTENT-SYNC-WORKFLOW.md).

Obsidian is **not** used by the permanent workflow; it has been retired (see [docs/OBSIDIAN-RETIREMENT-REPORT.md](./docs/OBSIDIAN-RETIREMENT-REPORT.md)). The completed migration is recorded in [docs/audit/FINAL-CONTENT-MIGRATION-REPORT.md](./docs/audit/FINAL-CONTENT-MIGRATION-REPORT.md); migration-era scripts and staging artifacts are archived outside the repository.

Validation: `npm run sync:validate` (includes MDX + KaTeX compilation via `scripts/audit/compile_mdx_check.mjs` and the production build). Browser embed checks: `npm run build` then `npm run test:browser`.