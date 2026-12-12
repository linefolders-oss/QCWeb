import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database } from '../../types/database';

export type CourseProgressSummary = {
	courseSlug: string;
	courseTitle: string;
	courseHref: string;
	totalLessons: number;
	completedLessons: number;
	percentComplete: number;
	continueHref: string | null;
};

export type DashboardProgress = {
	totalTrackableLessons: number;
	completedLessons: number;
	percentComplete: number;
	recentLessons: {
		lessonId: string;
		title: string;
		path: string;
		lastAccessedAt: string;
		completed: boolean;
	}[];
	courses: CourseProgressSummary[];
};

type LessonRow = {
	id: string;
	path: string;
	title: string;
	sort_order: number;
	course_id: string;
	status: string;
};

type CourseRow = {
	id: string;
	slug: string;
	title: string;
};

type ProgressRow = {
	lesson_id: string;
	last_accessed_at: string;
	completed: boolean;
	first_accessed_at: string;
};

const COURSE_HREFS: Record<string, string> = {
	'basic-mathematics': '/basic-mathematics/essence-linear-algebra/',
	'quantum-mechanics': '/quantum-mechanics/',
	supplementary: '/quantum-mechanics/supplementary/',
};

export async function fetchDashboardProgress(
	supabase: SupabaseClient<Database>,
	userId: string,
	recentLimit = 5,
): Promise<DashboardProgress | null> {
	const [{ data: lessons, error: lessonsError }, { data: courses, error: coursesError }, { data: progress, error: progressError }] =
		await Promise.all([
			supabase.from('lessons').select('id, path, title, sort_order, course_id, status').eq('status', 'active'),
			supabase.from('courses').select('id, slug, title'),
			supabase
				.from('lesson_progress')
				.select('lesson_id, last_accessed_at, completed, first_accessed_at')
				.eq('user_id', userId),
		]);

	if (lessonsError || coursesError || progressError || !lessons || !courses || !progress) {
		return null;
	}

	const courseById = new Map<string, CourseRow>(courses.map((c) => [c.id, c]));
	const progressByLesson = new Map<string, ProgressRow>(progress.map((p) => [p.lesson_id, p]));

	const activeLessons = lessons as LessonRow[];
	const totalTrackableLessons = activeLessons.length;
	let completedLessons = 0;
	for (const lesson of activeLessons) {
		const row = progressByLesson.get(lesson.id);
		if (row?.completed) completedLessons += 1;
	}
	const percentComplete =
		totalTrackableLessons === 0 ? 0 : Math.round((completedLessons / totalTrackableLessons) * 100);

	const lessonsByCourse = new Map<string, LessonRow[]>();
	for (const lesson of activeLessons) {
		const list = lessonsByCourse.get(lesson.course_id) ?? [];
		list.push(lesson);
		lessonsByCourse.set(lesson.course_id, list);
	}
	for (const list of lessonsByCourse.values()) {
		list.sort((a, b) => a.sort_order - b.sort_order || a.id.localeCompare(b.id));
	}

	const recentLessons = [...progress]
		.sort((a, b) => Date.parse(b.last_accessed_at) - Date.parse(a.last_accessed_at))
		.slice(0, recentLimit)
		.map((row) => {
			const lesson = activeLessons.find((l) => l.id === row.lesson_id);
			return lesson
				? {
						lessonId: lesson.id,
						title: lesson.title,
						path: lesson.path,
						lastAccessedAt: row.last_accessed_at,
						completed: row.completed,
					}
				: null;
		})
		.filter((x): x is NonNullable<typeof x> => x !== null);

	const courseSummaries: CourseProgressSummary[] = [];
	for (const course of courses as CourseRow[]) {
		const courseLessons = lessonsByCourse.get(course.id) ?? [];
		let courseCompleted = 0;
		let continueHref: string | null = null;

		for (const lesson of courseLessons) {
			const row = progressByLesson.get(lesson.id);
			if (row?.completed) courseCompleted += 1;
			if (!continueHref && (!row || !row.completed)) {
				continueHref = lesson.path;
			}
		}
		if (!continueHref && courseLessons[0]) {
			continueHref = courseLessons[0].path;
		}

		const total = courseLessons.length;
		courseSummaries.push({
			courseSlug: course.slug,
			courseTitle: course.title,
			courseHref: COURSE_HREFS[course.slug] ?? `/${course.slug}/`,
			totalLessons: total,
			completedLessons: courseCompleted,
			percentComplete: total === 0 ? 0 : Math.round((courseCompleted / total) * 100),
			continueHref,
		});
	}

	courseSummaries.sort((a, b) => a.courseSlug.localeCompare(b.courseSlug));

	return {
		totalTrackableLessons,
		completedLessons,
		percentComplete,
		recentLessons,
		courses: courseSummaries,
	};
}