import type { APIRoute } from 'astro';
import { requireAuthenticatedApi, jsonResponse } from '../../../lib/auth/api';
import { fetchDashboardProgress } from '../../../lib/progress/dashboard';

export const prerender = false;

export const GET: APIRoute = async (context) => {
	const auth = await requireAuthenticatedApi(context);
	if (!auth.ok) return auth.response;

	const limitParam = context.url.searchParams.get('limit');
	const limit = limitParam ? Math.min(20, Math.max(1, Number(limitParam))) : 5;
	if (limitParam && Number.isNaN(limit)) {
		return jsonResponse({ error: 'Invalid limit.' }, 400, auth.headers);
	}

	const dashboard = await fetchDashboardProgress(auth.supabase, auth.user.id, limit);
	if (!dashboard) {
		return jsonResponse({ error: 'Could not load recent lessons.' }, 500, auth.headers);
	}

	return jsonResponse({ recentLessons: dashboard.recentLessons }, 200, auth.headers);
};