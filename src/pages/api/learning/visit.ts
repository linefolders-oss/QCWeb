import type { APIRoute } from 'astro';
import { requireAuthenticatedApi, jsonResponse } from '../../../lib/auth/api';
import { parseLessonId } from '../../../lib/progress/validate';
import { recordLessonVisit } from '../../../lib/progress/repository';

export const prerender = false;

async function readBody(request: Request): Promise<Record<string, unknown>> {
	const contentType = request.headers.get('content-type') ?? '';
	if (contentType.includes('application/json')) {
		return (await request.json()) as Record<string, unknown>;
	}
	const fd = await request.formData();
	return Object.fromEntries(fd.entries());
}

export const POST: APIRoute = async (context) => {
	const auth = await requireAuthenticatedApi(context);
	if (!auth.ok) return auth.response;

	const body = await readBody(context.request);
	const lessonId = parseLessonId(body.lessonId);
	if (!lessonId) {
		return jsonResponse({ error: 'Invalid lesson id.' }, 400, auth.headers);
	}

	const result = await recordLessonVisit(auth.supabase, auth.user.id, lessonId);
	if (!result.ok) {
		if (result.reason === 'unknown_lesson') {
			return jsonResponse({ error: 'Lesson not found in catalogue.' }, 404, auth.headers);
		}
		return jsonResponse({ error: 'Could not record visit.' }, 500, auth.headers);
	}

	return jsonResponse(
		{
			lessonId,
			firstAccessedAt: result.progress.first_accessed_at,
			lastAccessedAt: result.progress.last_accessed_at,
			completed: result.progress.completed,
			completedAt: result.progress.completed_at,
		},
		200,
		auth.headers,
	);
};