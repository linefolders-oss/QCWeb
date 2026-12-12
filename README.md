# Quantum Mechanics Learning

Standalone Astro + Starlight site for mathematics and quantum mechanics lessons. Developed and maintained as a normal web project (Markdown, MDX, components, static assets).

## Prerequisites

- Node.js 22+

## Commands

| Command | Action |
|---------|--------|
| `npm install` | Install dependencies |
| `npm run dev` | Dev server — default http://localhost:4321 |
| `npm run build` | Production build + Pagefind search index |
| `npm run preview` | Preview `dist/` locally |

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

## Migration (future)

Legacy course material will be brought in lesson by lesson as Starlight docs and/or `public/` assets. This repo does not depend on any note-taking app.