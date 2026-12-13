import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database } from '../../types/database';
import { getCourses } from './catalog';
import { discoverCatalogFromDocsRoot, type CatalogDiscoveryReport } from './discover-catalog';
import { planCatalogSync, fetchAllLessons, type CatalogPlan } from './catalog-plan';

export { planCatalogSync, fetchAllLessons } from './catalog-plan';
export type { CatalogPlan, CatalogPlanOperation, CatalogOpType } from './catalog-plan';

export type CatalogSyncReport = {
	discovery: CatalogDiscoveryReport;
	plan?: CatalogPlan;
	coursesUpserted: number;
	lessonsAdded: number;
	lessonsUpdated: number;
	lessonsArchived: number;
	lessonsUnchanged: number;
	archiveCandidatesReported: number;
	errors: string[];
	dryRun: boolean;
};

export type CatalogSyncOptions = {
	apply?: boolean;
	allowArchive?: boolean;
	/** When set, only these lesson IDs may be archived (explicit review). */
	archiveLessonIds?: string[];
	plan?: CatalogPlan;
};

export async function syncCatalogToDatabase(
	admin: SupabaseClient<Database>,
	discovery: CatalogDiscoveryReport = discoverCatalogFromDocsRoot(),
	options: CatalogSyncOptions = {},
): Promise<CatalogSyncReport> {
	const dryRun = !options.apply;
	const plan = options.plan ?? (await planCatalogSync(admin, discovery));
	const errors: string[] = [];

	if (discovery.issues.some((i) => i.severity === 'error')) {
		errors.push('Content validation failed — fix discovery errors before syncing.');
		return report(discovery, plan, 0, 0, 0, 0, 0, 0, errors, dryRun);
	}

	if (dryRun) {
		return report(
			discovery,
			plan,
			0,
			plan.lessonsToCreate,
			plan.lessonsToUpdate,
			0,
			plan.lessonsUnchanged,
			plan.archiveCandidates,
			errors,
			true,
		);
	}

	const courseDefs = getCourses();
	let coursesUpserted = 0;
	const courseIdBySlug = new Map<string, string>();

	for (const course of courseDefs) {
		const { data, error } = await admin
			.from('courses')
			.upsert(
				{
					slug: course.id,
					title: course.title,
					description: course.description,
				},
				{ onConflict: 'slug' },
			)
			.select('id, slug')
			.single();
		if (error || !data) {
			errors.push(`Failed to upsert course ${course.id}: ${error?.message ?? 'unknown'}`);
			continue;
		}
		courseIdBySlug.set(data.slug, data.id);
		coursesUpserted += 1;
	}

	if (errors.length > 0) {
		return report(discovery, plan, coursesUpserted, 0, 0, 0, 0, 0, errors, false);
	}

	const { lessons: existingLessons, error: existingError } = await fetchAllLessons(admin);
	if (existingError) {
		errors.push(`Failed to read lessons: ${existingError}`);
		return report(discovery, plan, coursesUpserted, 0, 0, 0, 0, 0, errors, false);
	}

	const existingById = new Map(existingLessons.map((l) => [l.id, l]));
	let lessonsAdded = 0;
	let lessonsUpdated = 0;
	let lessonsUnchanged = 0;

	for (const op of plan.operations) {
		if (op.opType === 'unchanged' && op.lessonId) {
			lessonsUnchanged += 1;
			continue;
		}
		if (op.opType !== 'create_lesson' && op.opType !== 'update_metadata') continue;
		const lesson = discovery.lessons.find((l) => l.id === op.lessonId);
		if (!lesson) continue;
		const courseId = courseIdBySlug.get(lesson.courseSlug);
		if (!courseId) {
			errors.push(`Missing course row for slug ${lesson.courseSlug}`);
			continue;
		}
		const slugSegment = lesson.id.split('/').pop() ?? lesson.id;
		const row = {
			id: lesson.id,
			course_id: courseId,
			slug: slugSegment,
			title: lesson.title,
			path: lesson.path,
			sort_order: lesson.sortOrder,
			status: 'active' as const,
		};
		const prev = existingById.get(lesson.id);
		if (!prev) {
			const { error } = await admin.from('lessons').insert(row);
			if (error) errors.push(`Insert lesson ${lesson.id}: ${error.message}`);
			else lessonsAdded += 1;
			continue;
		}
		const { error } = await admin
			.from('lessons')
			.update({
				title: row.title,
				path: row.path,
				sort_order: row.sort_order,
				course_id: row.course_id,
				status: 'active',
			})
			.eq('id', lesson.id);
		if (error) errors.push(`Update lesson ${lesson.id}: ${error.message}`);
		else lessonsUpdated += 1;
	}

	let lessonsArchived = 0;
	let archiveCandidatesReported = plan.archiveCandidates;
	const archiveAllowSet = new Set(options.archiveLessonIds ?? []);
	if (options.allowArchive && archiveAllowSet.size > 0) {
		for (const op of plan.operations) {
			if (op.opType !== 'archive_candidate' || !op.lessonId) continue;
			if (!archiveAllowSet.has(op.lessonId)) continue;
			const { error } = await admin
				.from('lessons')
				.update({ status: 'archived' })
				.eq('id', op.lessonId);
			if (error) errors.push(`Archive lesson ${op.lessonId}: ${error.message}`);
			else lessonsArchived += 1;
		}
	}

	return report(
		discovery,
		plan,
		coursesUpserted,
		lessonsAdded,
		lessonsUpdated,
		lessonsArchived,
		lessonsUnchanged,
		archiveCandidatesReported,
		errors,
		false,
	);
}

function report(
	discovery: CatalogDiscoveryReport,
	plan: CatalogPlan | undefined,
	coursesUpserted: number,
	lessonsAdded: number,
	lessonsUpdated: number,
	lessonsArchived: number,
	lessonsUnchanged: number,
	archiveCandidatesReported: number,
	errors: string[],
	dryRun: boolean,
): CatalogSyncReport {
	return {
		discovery,
		plan,
		coursesUpserted,
		lessonsAdded,
		lessonsUpdated,
		lessonsArchived,
		lessonsUnchanged,
		archiveCandidatesReported,
		errors,
		dryRun,
	};
}