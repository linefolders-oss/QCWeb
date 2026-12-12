import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database } from '../../types/database';
import { getCourses } from './catalog';
import { discoverCatalogFromDocsRoot, type CatalogDiscoveryReport } from './discover-catalog';

export type CatalogSyncReport = {
	discovery: CatalogDiscoveryReport;
	coursesUpserted: number;
	lessonsAdded: number;
	lessonsUpdated: number;
	lessonsArchived: number;
	lessonsUnchanged: number;
	errors: string[];
};

export async function syncCatalogToDatabase(
	admin: SupabaseClient<Database>,
	discovery: CatalogDiscoveryReport = discoverCatalogFromDocsRoot(),
): Promise<CatalogSyncReport> {
	const errors: string[] = [];
	if (discovery.issues.some((i) => i.severity === 'error')) {
		errors.push('Content validation failed — fix discovery errors before syncing.');
		return {
			discovery,
			coursesUpserted: 0,
			lessonsAdded: 0,
			lessonsUpdated: 0,
			lessonsArchived: 0,
			lessonsUnchanged: 0,
			errors,
		};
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
		return {
			discovery,
			coursesUpserted,
			lessonsAdded: 0,
			lessonsUpdated: 0,
			lessonsArchived: 0,
			lessonsUnchanged: 0,
			errors,
		};
	}

	const discoveredIds = new Set(discovery.lessons.map((l) => l.id));
	const { data: existingLessons, error: existingError } = await admin
		.from('lessons')
		.select('id, title, path, sort_order, course_id, status');

	if (existingError || !existingLessons) {
		errors.push(`Failed to read lessons: ${existingError?.message ?? 'unknown'}`);
		return {
			discovery,
			coursesUpserted,
			lessonsAdded: 0,
			lessonsUpdated: 0,
			lessonsArchived: 0,
			lessonsUnchanged: 0,
			errors,
		};
	}

	const existingById = new Map(existingLessons.map((l) => [l.id, l]));
	let lessonsAdded = 0;
	let lessonsUpdated = 0;
	let lessonsUnchanged = 0;

	for (const lesson of discovery.lessons) {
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
		const changed =
			prev.title !== row.title ||
			prev.path !== row.path ||
			prev.sort_order !== row.sort_order ||
			prev.course_id !== row.course_id ||
			prev.status !== 'active';
		if (!changed) {
			lessonsUnchanged += 1;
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
	for (const existing of existingLessons) {
		if (discoveredIds.has(existing.id) || existing.status === 'archived') continue;
		const { error } = await admin.from('lessons').update({ status: 'archived' }).eq('id', existing.id);
		if (error) errors.push(`Archive lesson ${existing.id}: ${error.message}`);
		else lessonsArchived += 1;
	}

	return {
		discovery,
		coursesUpserted,
		lessonsAdded,
		lessonsUpdated,
		lessonsArchived,
		lessonsUnchanged,
		errors,
	};
}