import type { APIRoute } from 'astro';
import { createSupabaseFromApiContext } from '../../../lib/supabase/server';

export const prerender = false;

export const POST: APIRoute = async (context) => {
	const headers = new Headers();
	const supabase = createSupabaseFromApiContext(context, headers);
	await supabase.auth.signOut();
	return context.redirect('/');
};