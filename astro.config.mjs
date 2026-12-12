// @ts-check
import { defineConfig } from 'astro/config';
import node from '@astrojs/node';
import starlight from '@astrojs/starlight';
import { unified } from '@astrojs/markdown-remark';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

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
			sidebar: [
				{ label: 'Home', link: '/' },
				{
					label: 'Basic Mathematics',
					items: [
						{
							label: 'Essence of Linear Algebra',
							items: [
								{
									autogenerate: {
										directory: 'basic-mathematics/essence-linear-algebra',
									},
								},
							],
						},
						{
							label: 'Summation',
							link: '/basic-mathematics/summation/',
						},
						{
							label: 'Products',
							link: '/basic-mathematics/products/',
						},
					],
				},
				{
					label: 'Quantum Mechanics',
					items: [
						{ label: 'Course overview', link: '/quantum-mechanics/' },
						{
							label: 'Module 01 — Pre-Course Videos and Notes',
							items: [
								{
									autogenerate: {
										directory: 'quantum-mechanics/module-01-pre-course',
									},
								},
							],
						},
						{
							label: 'Module 02 — Mathematical Foundations Part A',
							items: [
								{
									autogenerate: {
										directory:
											'quantum-mechanics/module-02-mathematical-foundations-part-a',
									},
								},
							],
						},
						{
							label: 'Module 03 — QC Foundations',
							items: [
								{
									autogenerate: {
										directory: 'quantum-mechanics/module-03-qc-foundations',
									},
								},
							],
						},
						{
							label: 'Module 04 — QC Foundations Continued',
							items: [
								{
									autogenerate: {
										directory:
											'quantum-mechanics/module-04-qc-foundations-continued',
									},
								},
							],
						},
						{
							label: 'Module 05 — Core Algorithms',
							items: [
								{
									autogenerate: {
										directory: 'quantum-mechanics/module-05-core-algorithms',
									},
								},
							],
						},
						{
							label: 'Module 06 — Gates, Circuits and Algorithms',
							items: [
								{
									autogenerate: {
										directory:
											'quantum-mechanics/module-06-gates-circuits-algorithms',
									},
								},
							],
						},
						{
							label: 'Module 07 — Gates, Circuits and Algorithms',
							items: [
								{
									autogenerate: {
										directory:
											'quantum-mechanics/module-07-gates-circuits-algorithms',
									},
								},
							],
						},
						{
							label: 'Module 08 — Gates, Circuits and Algorithms',
							items: [
								{
									autogenerate: {
										directory:
											'quantum-mechanics/module-08-gates-circuits-algorithms',
									},
								},
							],
						},
						{
							label: 'Supplementary & reference',
							items: [
								{
									autogenerate: {
										directory: 'quantum-mechanics/supplementary',
									},
								},
							],
						},
					],
				},
			],
			social: [],
		}),
	],
});