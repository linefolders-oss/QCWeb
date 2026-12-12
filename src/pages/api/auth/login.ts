import type { APIRoute } from 'astro';
import { createSupabaseFromApiContext } from '../../../lib/supabase/server';
import { safeRedirectPath } from '../../../lib/auth/redirect';
import { validateLogin } from '../../../lib/auth/validation';
import { isEmailVerified } from '../../../lib/auth/session';

export const prerender = false;

async function readForm(request: Request) {
	const contentType = request.headers.get('content-type') ?? '';
	if (contentType.includes('application/json')) {
		return (await request.json()) as Record<string, string>;
	}
	const fd = await request.formData();
	return Object.fromEntries(fd.entries()) as Record<string, string>;
}

export const POST: APIRoute = async (context) => {
	const headers = new Headers();
	const supabase = createSupabaseFromApiContext(context, headers);
	const body = await readForm(context.request);

	const errors = validateLogin({
		email: String(body.email ?? ''),
		password: String(body.password ?? ''),
	});
	if (Object.keys(errors).length > 0) {
		const params = new URLSearchParams({ error: 'validation', ...errors });
		return context.redirect(`/login/?${params.toString()}`);
	}

	const email = String(body.email).trim().toLowerCase();
	const { data, error } = await supabase.auth.signInWithPassword({
		email,
		password: String(body.password),
	});

	if (error || !data.user) {
		const message = 'Invalid email or password.';
		return context.redirect(`/login/?error=${encodeURIComponent(message)}`);
	}

	if (!isEmailVerified(data.user)) {
		await supabase.auth.signOut();
		return context.redirect(
			`/auth/check-email/?email=${encodeURIComponent(email)}&reason=verify`,
		);
	}

	const redirectTo = safeRedirectPath(body.redirect ?? body.next);
	return context.redirect(redirectTo);
};