import type { APIRoute } from 'astro';

export const prerender = false;

/** Liveness check for Render and other hosts — no auth, no secrets, no database. */
export const GET: APIRoute = () => {
	return new Response(JSON.stringify({ status: 'ok' }), {
		status: 200,
		headers: {
			'Content-Type': 'application/json',
			'Cache-Control': 'no-store',
		},
	});
};