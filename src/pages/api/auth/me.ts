import type { APIRoute } from 'astro';
import { createSupabaseFromApiContext } from '../../../lib/supabase/server';
import { isEmailVerified } from '../../../lib/auth/session';

export const prerender = false;

export const GET: APIRoute = async (context) => {
	const headers = new Headers({ 'Content-Type': 'application/json' });
	headers.set('Cache-Control', 'private, no-store');

	const supabase = createSupabaseFromApiContext(context, headers);
	const { data, error } = await supabase.auth.getUser();

	if (error || !data.user) {
		return new Response(JSON.stringify({ authenticated: false }), { status: 200, headers });
	}

	return new Response(
		JSON.stringify({
			authenticated: true,
			emailVerified: isEmailVerified(data.user),
			email: data.user.email,
		}),
		{ status: 200, headers },
	);
};