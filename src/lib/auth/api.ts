import type { APIContext } from 'astro';
import type { User } from '@supabase/supabase-js';
import { createSupabaseFromApiContext } from '../supabase/server';
import { isEmailVerified } from './session';

export type ApiAuthResult =
	| { ok: true; user: User; supabase: ReturnType<typeof createSupabaseFromApiContext>; headers: Headers }
	| { ok: false; response: Response };

export async function requireAuthenticatedApi(context: APIContext): Promise<ApiAuthResult> {
	const headers = new Headers({ 'Content-Type': 'application/json', 'Cache-Control': 'private, no-store' });
	const supabase = createSupabaseFromApiContext(context, headers);
	const { data, error } = await supabase.auth.getUser();
	if (error || !data.user) {
		return {
			ok: false,
			response: new Response(JSON.stringify({ error: 'Authentication required.' }), {
				status: 401,
				headers,
			}),
		};
	}
	if (!isEmailVerified(data.user)) {
		return {
			ok: false,
			response: new Response(JSON.stringify({ error: 'Email verification required.' }), {
				status: 403,
				headers,
			}),
		};
	}
	return { ok: true, user: data.user, supabase, headers };
}

export function jsonResponse(body: unknown, status: number, headers: Headers): Response {
	return new Response(JSON.stringify(body), { status, headers });
}