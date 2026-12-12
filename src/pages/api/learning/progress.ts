import type { APIRoute } from 'astro';
import { requireAuthenticatedApi, jsonResponse } from '../../../lib/auth/api';
import { parseLessonId } from '../../../lib/progress/validate';
import { fetchLessonProgressForUser, setLessonCompleted } from '../../../lib/progress/repository';

export const prerender = false;

export const GET: APIRoute = async (context) => {
	const auth = await requireAuthenticatedApi(context);
	if (!auth.ok) return auth.response;

	const lessonIdParam = context.url.searchParams.get('lessonId');
	const lessonId = lessonIdParam ? parseLessonId(lessonIdParam) : null;
	if (lessonIdParam && !lessonId) {
		return jsonResponse({ error: 'Invalid lesson id.' }, 400, auth.headers);
	}

	const rows = await fetchLessonProgressForUser(auth.supabase, auth.user.id, lessonId ?? undefined);
	const progress = rows.map((row) => ({
		lessonId: row.lesson_id,
		firstAccessedAt: row.first_accessed_at,
		lastAccessedAt: row.last_accessed_at,
		completed: row.completed,
		completedAt: row.completed_at,
	}));

	if (lessonId) {
		return jsonResponse({ lessonId, progress: progress[0] ?? null }, 200, auth.headers);
	}
	return jsonResponse({ progress }, 200, auth.headers);
};

export const PATCH: APIRoute = async (context) => {
	const auth = await requireAuthenticatedApi(context);
	if (!auth.ok) return auth.response;

	let body: Record<string, unknown>;
	try {
		body = (await context.request.json()) as Record<string, unknown>;
	} catch {
		return jsonResponse({ error: 'Invalid JSON body.' }, 400, auth.headers);
	}

	const lessonId = parseLessonId(body.lessonId);
	if (!lessonId) {
		return jsonResponse({ error: 'Invalid lesson id.' }, 400, auth.headers);
	}
	if (typeof body.completed !== 'boolean') {
		return jsonResponse({ error: 'completed must be a boolean.' }, 400, auth.headers);
	}

	const result = await setLessonCompleted(auth.supabase, auth.user.id, lessonId, body.completed);
	if (!result.ok) {
		if (result.reason === 'unknown_lesson') {
			return jsonResponse({ error: 'Lesson not found in catalogue.' }, 404, auth.headers);
		}
		if (result.reason === 'no_progress') {
			return jsonResponse({ error: 'No progress record for this lesson.' }, 404, auth.headers);
		}
		return jsonResponse({ error: 'Could not update progress.' }, 500, auth.headers);
	}

	return jsonResponse(
		{
			lessonId,
			completed: result.progress.completed,
			completedAt: result.progress.completed_at,
			lastAccessedAt: result.progress.last_accessed_at,
			firstAccessedAt: result.progress.first_accessed_at,
		},
		200,
		auth.headers,
	);
};