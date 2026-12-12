import { defineMiddleware } from 'astro:middleware';
import { createSupabaseServerClient } from './lib/supabase/server';

function supabaseConfigured(): boolean {
	return Boolean(
		import.meta.env.PUBLIC_SUPABASE_URL && import.meta.env.PUBLIC_SUPABASE_PUBLISHABLE_KEY,
	);
}

export const onRequest = defineMiddleware(async (context, next) => {
	context.locals.user = null;
	context.locals.emailVerified = false;

	if (!supabaseConfigured()) {
		return next();
	}

	const responseHeaders = new Headers();
	const supabase = createSupabaseServerClient({
		request: context.request,
		cookies: context.cookies,
		responseHeaders,
	});

	const { data, error } = await supabase.auth.getUser();
	if (!error && data.user) {
		context.locals.user = data.user;
		context.locals.emailVerified = Boolean(data.user.email_confirmed_at);
	}

	const response = await next();
	for (const [key, value] of responseHeaders) {
		response.headers.set(key, value);
	}
	return response;
});