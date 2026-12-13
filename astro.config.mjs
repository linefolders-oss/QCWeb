// @ts-check
import { defineConfig } from 'astro/config';
import node from '@astrojs/node';
import starlight from '@astrojs/starlight';
import { unified } from '@astrojs/markdown-remark';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import { buildStarlightSidebar } from './src/lib/navigation/build-starlight-sidebar.ts';

// https://astro.build/config
export default defineConfig({
	// SSR for auth, API routes, and session middleware; Starlight lesson pages prerender at build.
	output: 'server',
	adapter: node({ mode: 'standalone' }),
	markdown: {
		processor: unified({
			remarkPlugins: [remarkMath],
			rehypePlugins: [rehypeKatex],
		}),
	},
	mdx: {
		remarkPlugins: [remarkMath],
		rehypePlugins: [rehypeKatex],
	},
	vite: {
		ssr: {
			noExternal: ['katex'],
		},
	},
	integrations: [
		starlight({
			title: 'Quantum Mechanics Learning',
			description:
				'Structured mathematics and quantum mechanics lessons with equations and interactive visuals.',
			customCss: ['./src/styles/custom.css', 'katex/dist/katex.min.css'],
			components: {
				SocialIcons: './src/components/overrides/SocialIcons.astro',
				PageTitle: './src/components/overrides/PageTitle.astro',
			},
			markdown: {
				remarkPlugins: [remarkMath],
				rehypePlugins: [rehypeKatex],
			},
			sidebar: buildStarlightSidebar(),
			social: [],
		}),
	],
});