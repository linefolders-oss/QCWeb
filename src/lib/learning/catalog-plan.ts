import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database } from '../../types/database';
import { getCourses } from './catalog';
import { discoverCatalogFromDocsRoot, type CatalogDiscoveryReport } from './discover-catalog';
import { buildCatalogManifest } from './catalog-manifest';

export type CatalogOpType =
	| 'create_course'
	| 'create_lesson'
	| 'update_metadata'
	| 'unchanged'
	| 'protected_existing'
	| 'archive_candidate'
	| 'conflict'
	| 'invalid';

export type CatalogPlanOperation = {
	opType: CatalogOpType;
	lessonId?: string;
	courseSlug?: string;
	reason: string;
	details?: Record<string, unknown>;
};

export type CatalogPlan = {
	discovery: CatalogDiscoveryReport;
	manifestLessonIds: string[];
	operations: CatalogPlanOperation[];
	blockingCount: number;
	coursesToCreate: number;
	lessonsToCreate: number;
	lessonsToUpdate: number;
	lessonsUnchanged: number;
	archiveCandidates: number;
	databaseLessonCount: number | null;
	incompleteDatabaseRead: boolean;
};

type ExistingLesson = {
	id: string;
	title: string;
	path: string;
	sort_order: number;
	course_id: string;
	status: string;
};

export async function fetchAllLessons(
	admin: SupabaseClient<Database>,
): Promise<{ lessons: ExistingLesson[]; incomplete: boolean; error?: string }> {
	const pageSize = 500;
	let from = 0;
	const all: ExistingLesson[] = [];
	while (true) {
		const { data, error } = await admin
			.from('lessons')
			.select('id, title, path, sort_order, course_id, status')
			.range(from, from + pageSize - 1);
		if (error) return { lessons: [], incomplete: true, error: error.message };
		if (!data?.length) break;
		all.push(...data);
		if (data.length < pageSize) break;
		from += pageSize;
		if (from > 50_000) return { lessons: all, incomplete: true, error: 'pagination safety limit' };
	}
	return { lessons: all, incomplete: false };
}

export async function planCatalogSync(
	admin: SupabaseClient<Database> | null,
	discovery: CatalogDiscoveryReport = discoverCatalogFromDocsRoot(),
): Promise<CatalogPlan> {
	const manifest = buildCatalogManifest();
	const operations: CatalogPlanOperation[] = [];
	let blockingCount = 0;

	if (discovery.issues.some((i) => i.severity === 'error')) {
		for (const issue of discovery.issues.filter((i) => i.severity === 'error')) {
			operations.push({
				opType: 'invalid',
				reason: `${issue.code}: ${issue.message}`,
				lessonId: issue.lessonId,
			});
		}
		blockingCount += 1;
		return emptyPlan(discovery, manifest.lessonIds, operations, blockingCount, null, false);
	}

	if (!admin) {
		return summarizePlan(discovery, manifest.lessonIds, operations, blockingCount, null, false);
	}

	const courseDefs = getCourses();

	const { lessons: existingLessons, incomplete, error } = await fetchAllLessons(admin);
	if (error) {
		operations.push({ opType: 'conflict', reason: `database read failed: ${error}` });
		blockingCount += 1;
		return emptyPlan(discovery, manifest.lessonIds, operations, blockingCount, null, true);
	}

	const existingById = new Map(existingLessons.map((l) => [l.id, l]));
	const discoveredIds = new Set(discovery.lessons.map((l) => l.id));
	const courseIdBySlug = new Map<string, string>();

	const { data: courseRows, error: courseErr } = await admin
		.from('courses')
		.select('id, slug, title, description');
	if (courseErr) {
		operations.push({ opType: 'conflict', reason: `courses read failed: ${courseErr.message}` });
		blockingCount += 1;
	} else {
		for (const row of courseRows ?? []) {
			courseIdBySlug.set(row.slug, row.id);
		}
	}

	for (const course of courseDefs) {
		const row = (courseRows ?? []).find((r) => r.slug === course.id);
		if (!row) {
			operations.push({
				opType: 'create_course',
				courseSlug: course.id,
				reason: 'course row missing in database',
			});
		} else if (row.title !== course.title || row.description !== course.description) {
			operations.push({
				opType: 'update_metadata',
				courseSlug: course.id,
				reason: 'course title or description differs',
			});
		} else {
			operations.push({
				opType: 'unchanged',
				courseSlug: course.id,
				reason: 'course metadata matches',
			});
		}
	}

	for (const lesson of discovery.lessons) {
		const prev = existingById.get(lesson.id);
		const slugSegment = lesson.id.split('/').pop() ?? lesson.id;
		const row = {
			title: lesson.title,
			path: lesson.path,
			sort_order: lesson.sortOrder,
			courseSlug: lesson.courseSlug,
			slug: slugSegment,
		};
		if (!prev) {
			operations.push({
				opType: 'create_lesson',
				lessonId: lesson.id,
				courseSlug: lesson.courseSlug,
				reason: 'new lesson row',
			});
			continue;
		}
		const courseId = courseIdBySlug.get(lesson.courseSlug);
		const changed =
			prev.title !== row.title ||
			prev.path !== row.path ||
			prev.sort_order !== row.sort_order ||
			(courseId && prev.course_id !== courseId) ||
			prev.status !== 'active';
		if (!changed) {
			operations.push({
				opType: 'unchanged',
				lessonId: lesson.id,
				reason: 'metadata matches',
			});
		} else {
			operations.push({
				opType: 'update_metadata',
				lessonId: lesson.id,
				courseSlug: lesson.courseSlug,
				reason: 'metadata differs',
				details: { preservesProgress: true },
			});
		}
	}

	for (const existing of existingLessons) {
		if (discoveredIds.has(existing.id) || existing.status === 'archived') continue;
		operations.push({
			opType: 'archive_candidate',
			lessonId: existing.id,
			reason:
				'lesson in database but not in published catalogue — requires explicit archive authorization',
			details: { protectedProgress: true },
		});
	}

	return summarizePlan(
		discovery,
		manifest.lessonIds,
		operations,
		blockingCount,
		existingLessons.length,
		incomplete,
	);
}

function emptyPlan(
	discovery: CatalogDiscoveryReport,
	manifestLessonIds: string[],
	operations: CatalogPlanOperation[],
	blockingCount: number,
	dbCount: number | null,
	incomplete: boolean,
): CatalogPlan {
	return summarizePlan(discovery, manifestLessonIds, operations, blockingCount, dbCount, incomplete);
}

function summarizePlan(
	discovery: CatalogDiscoveryReport,
	manifestLessonIds: string[],
	operations: CatalogPlanOperation[],
	blockingCount: number,
	databaseLessonCount: number | null,
	incompleteDatabaseRead: boolean,
): CatalogPlan {
	if (incompleteDatabaseRead) blockingCount += 1;
	return {
		discovery,
		manifestLessonIds,
		operations,
		blockingCount,
		coursesToCreate: operations.filter((o) => o.opType === 'create_course').length,
		lessonsToCreate: operations.filter(
			(o) => o.opType === 'create_lesson' && o.lessonId !== undefined,
		).length,
		lessonsToUpdate: operations.filter(
			(o) => o.opType === 'update_metadata' && o.lessonId !== undefined,
		).length,
		lessonsUnchanged: operations.filter((o) => o.opType === 'unchanged').length,
		archiveCandidates: operations.filter((o) => o.opType === 'archive_candidate').length,
		databaseLessonCount,
		incompleteDatabaseRead,
	};
}