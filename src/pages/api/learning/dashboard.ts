import type { APIRoute } from 'astro';
import { requireAuthenticatedApi, jsonResponse } from '../../../lib/auth/api';
import { fetchDashboardProgress } from '../../../lib/progress/dashboard';

export const prerender = false;

export const GET: APIRoute = async (context) => {
	const auth = await requireAuthenticatedApi(context);
	if (!auth.ok) return auth.response;

	const dashboard = await fetchDashboardProgress(auth.supabase, auth.user.id);
	if (!dashboard) {
		return jsonResponse({ error: 'Could not load dashboard.' }, 500, auth.headers);
	}

	return jsonResponse(dashboard, 200, auth.headers);
};