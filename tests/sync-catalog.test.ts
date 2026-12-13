import { describe, expect, it } from 'vitest';
import { mkdtempSync, writeFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { discoverCatalogFromDocsRoot } from '../src/lib/learning/discover-catalog';
import { buildCatalogManifest } from '../src/lib/learning/catalog-manifest';
import { planCatalogSync } from '../src/lib/learning/catalog-plan';
import { syncCatalogToDatabase } from '../src/lib/learning/sync-catalog';
import {
	assertCatalogApplyAllowed,
	CatalogApplyError,
	ENV_CATALOG_ALLOW_PRODUCTION_APPLY,
} from '../src/lib/learning/catalog-safety';
import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database } from '../src/types/database';

const BASELINE_IDS = JSON.parse(
	readFileSync(join(__dirname, 'fixtures/baseline-lesson-ids.json'), 'utf8'),
) as string[];

type LessonRow = {
	id: string;
	title: string;
	path: string;
	sort_order: number;
	course_id: string;
	status: string;
};

type CourseRow = { id: string; slug: string; title: string; description: string };

function createMockAdmin(initial: { lessons?: LessonRow[]; courses?: CourseRow[] }) {
	const lessons = [...(initial.lessons ?? [])];
	const courses = [...(initial.courses ?? [])];
	const writes: string[] = [];

	const admin = {
		from(table: string) {
			if (table === 'courses') {
				return {
					select(_cols: string) {
						return Promise.resolve({ data: courses, error: null });
					},
					upsert(payload: Record<string, unknown>, _opts?: unknown) {
						return {
							select() {
								return this;
							},
							single: async () => {
								writes.push(`upsert:courses`);
								const slug = payload.slug as string;
								let row = courses.find((c) => c.slug === slug);
								if (!row) {
									row = {
										id: `uuid-${courses.length + 1}`,
										slug,
										title: payload.title as string,
										description: payload.description as string,
									};
									courses.push(row);
								} else {
									row.title = payload.title as string;
									row.description = payload.description as string;
								}
								return { data: row, error: null };
							},
						};
					},
				};
			}
			return {
				select(_cols: string) {
					return this;
				},
				range(from: number, to: number) {
					const slice = lessons.slice(from, to + 1);
					return Promise.resolve({ data: slice, error: null });
				},
				insert(row: LessonRow) {
					writes.push(`insert:lessons:${row.id}`);
					lessons.push(row);
					return Promise.resolve({ error: null });
				},
				update(_row: Partial<LessonRow>) {
					return {
						eq(_col: string, id: string) {
							writes.push(`update:lessons:${id}`);
							const idx = lessons.findIndex((l) => l.id === id);
							if (idx >= 0) lessons[idx] = { ...lessons[idx], ..._row };
							return Promise.resolve({ error: null });
						},
					};
				},
			};
		},
	} as unknown as SupabaseClient<Database>;

	return { admin, writes, lessons, courses };
}

describe('catalogue manifest and planning', () => {
	it('preserves all 64 baseline lesson IDs', () => {
		const after = [...discoverCatalogFromDocsRoot().lessons.map((l) => l.id)].sort();
		expect(after).toEqual(BASELINE_IDS);
		expect(after).toHaveLength(64);
	});

	it('builds deterministic manifest ordering', () => {
		const a = buildCatalogManifest();
		const b = buildCatalogManifest();
		expect(a.lessonIds).toEqual(b.lessonIds);
		expect([...a.lessonIds].sort()).toEqual(BASELINE_IDS);
		expect(a.lessonIds).toEqual(discoverCatalogFromDocsRoot().lessons.map((l) => l.id));
	});

	it('discovers future module lesson in temporary docs root', () => {
		const root = mkdtempSync(join(tmpdir(), 'qm-catalog-'));
		const lessonDir = join(
			root,
			'quantum-mechanics/module-10-future-example/01-sample-lesson',
		);
		mkdirSync(lessonDir, { recursive: true });
		writeFileSync(
			join(lessonDir, 'sample-lesson.mdx'),
			`---
title: Sample Future Lesson
sidebar:
  order: 1
learning:
  trackProgress: true
---
# Body
`,
			'utf8',
		);
		const discovery = discoverCatalogFromDocsRoot(root);
		const id = 'quantum-mechanics/module-10-future-example/01-sample-lesson/sample-lesson';
		expect(discovery.lessons.some((l) => l.id === id)).toBe(true);
		expect(discovery.lessons.find((l) => l.id === id)?.courseSlug).toBe('quantum-mechanics');
	});

	it('dry-run performs no database writes', async () => {
		const discovery = discoverCatalogFromDocsRoot();
		const { admin, writes } = createMockAdmin({
			courses: [
				{
					id: 'c1',
					slug: 'quantum-mechanics',
					title: 'Quantum Mechanics (IIT Delhi sequence)',
					description: 'desc',
				},
			],
			lessons: discovery.lessons.slice(0, 3).map((l, i) => ({
				id: l.id,
				title: l.title,
				path: l.path,
				sort_order: l.sortOrder,
				course_id: 'c1',
				status: 'active',
			})),
		});
		const plan = await planCatalogSync(admin, discovery);
		await syncCatalogToDatabase(admin, discovery, { apply: false, plan });
		expect(writes).toHaveLength(0);
	});

	it('reports archive candidates without archiving on apply', async () => {
		const discovery = discoverCatalogFromDocsRoot();
		const orphanId = 'quantum-mechanics/module-99-orphan/lesson';
		const { admin, writes } = createMockAdmin({
			courses: [
				{
					id: 'c1',
					slug: 'quantum-mechanics',
					title: 'Quantum Mechanics (IIT Delhi sequence)',
					description: 'desc',
				},
			],
			lessons: [
				...discovery.lessons.map((l) => ({
					id: l.id,
					title: l.title,
					path: l.path,
					sort_order: l.sortOrder,
					course_id: 'c1',
					status: 'active',
				})),
				{
					id: orphanId,
					title: 'Orphan',
					path: '/orphan/',
					sort_order: 1,
					course_id: 'c1',
					status: 'active',
				},
			],
		});
		const plan = await planCatalogSync(admin, discovery);
		expect(plan.archiveCandidates).toBeGreaterThanOrEqual(1);
		await syncCatalogToDatabase(admin, discovery, { apply: true, plan });
		expect(writes.some((w) => w.includes(orphanId))).toBe(false);
	});

	it('blocks apply without production authorization flag', () => {
		const prev = process.env[ENV_CATALOG_ALLOW_PRODUCTION_APPLY];
		delete process.env[ENV_CATALOG_ALLOW_PRODUCTION_APPLY];
		try {
			expect(() =>
				assertCatalogApplyAllowed({
					apply: true,
					planBlocking: false,
					hasConflicts: false,
					incompleteDatabaseRead: false,
				}),
			).toThrow(CatalogApplyError);
		} finally {
			if (prev !== undefined) process.env[ENV_CATALOG_ALLOW_PRODUCTION_APPLY] = prev;
		}
	});

	it('does not archive without explicit archiveLessonIds', async () => {
		const discovery = discoverCatalogFromDocsRoot();
		const orphanId = 'orphan/lesson';
		const { admin, writes } = createMockAdmin({
			courses: [{ id: 'c1', slug: 'quantum-mechanics', title: 'Q', description: 'd' }],
			lessons: [
				...discovery.lessons.slice(0, 2).map((l) => ({
					id: l.id,
					title: l.title,
					path: l.path,
					sort_order: l.sortOrder,
					course_id: 'c1',
					status: 'active',
				})),
				{
					id: orphanId,
					title: 'Orphan',
					path: '/orphan/',
					sort_order: 1,
					course_id: 'c1',
					status: 'active',
				},
			],
		});
		const plan = await planCatalogSync(admin, discovery);
		process.env[ENV_CATALOG_ALLOW_PRODUCTION_APPLY] = '1';
		await syncCatalogToDatabase(admin, discovery, {
			apply: true,
			allowArchive: true,
			archiveLessonIds: [],
			plan,
		});
		expect(writes.some((w) => w.includes(orphanId))).toBe(false);
		delete process.env[ENV_CATALOG_ALLOW_PRODUCTION_APPLY];
	});

	it('repeated unchanged sync creates zero lesson writes', async () => {
		const discovery = discoverCatalogFromDocsRoot();
		const courseRows = [
			{
				id: 'c1',
				slug: 'basic-mathematics',
				title: 'Basic Mathematics',
				description:
					'Vectors, summation, products and the full Essence of Linear Algebra track — recommended foundation for the quantum modules.',
			},
			{
				id: 'c2',
				slug: 'quantum-mechanics',
				title: 'Quantum Mechanics (IIT Delhi sequence)',
				description:
					'Eight modules from pre-course refresher through gates, circuits, QFT, phase estimation and Shor — with hundreds of embedded interactives.',
			},
			{
				id: 'c3',
				slug: 'supplementary',
				title: 'Supplementary & reference',
				description:
					'Beginner-path notes, glossary, archival source maps and focused topics outside the numbered module sequence.',
			},
		];
		const lessonRows = discovery.lessons.map((l) => ({
			id: l.id,
			title: l.title,
			path: l.path,
			sort_order: l.sortOrder,
			course_id:
				l.courseSlug === 'basic-mathematics'
					? 'c1'
					: l.courseSlug === 'supplementary'
						? 'c3'
						: 'c2',
			status: 'active',
		}));
		const { admin, writes } = createMockAdmin({ courses: courseRows, lessons: lessonRows });
		const plan = await planCatalogSync(admin, discovery);
		expect(plan.lessonsToCreate).toBe(0);
		expect(plan.lessonsToUpdate).toBe(0);
		process.env[ENV_CATALOG_ALLOW_PRODUCTION_APPLY] = '1';
		await syncCatalogToDatabase(admin, discovery, { apply: true, plan });
		const lessonWrites = writes.filter((w) => w.startsWith('insert:lessons') || w.startsWith('update:lessons'));
		expect(lessonWrites).toHaveLength(0);
		delete process.env[ENV_CATALOG_ALLOW_PRODUCTION_APPLY];
	});
});