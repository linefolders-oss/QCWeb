import type { APIRoute } from 'astro';
import { createSupabaseFromApiContext } from '../../../lib/supabase/server';
import { authCallbackUrl } from '../../../lib/auth/redirect';
import { validateRegistration } from '../../../lib/auth/validation';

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
	const wantsJson = (context.request.headers.get('accept') ?? '').includes('application/json');
	const supabase = createSupabaseFromApiContext(context, headers);

	const body = await readForm(context.request);
	const errors = validateRegistration({
		displayName: String(body.displayName ?? body.display_name ?? ''),
		email: String(body.email ?? ''),
		password: String(body.password ?? ''),
		confirmPassword: String(body.confirmPassword ?? body.confirm_password ?? ''),
	});

	if (Object.keys(errors).length > 0) {
		if (wantsJson) {
			headers.set('Content-Type', 'application/json');
			return new Response(JSON.stringify({ ok: false, errors }), { status: 400, headers });
		}
		const params = new URLSearchParams({ error: 'validation', ...errors });
		return context.redirect(`/register/?${params.toString()}`);
	}

	const email = String(body.email).trim().toLowerCase();
	const displayName = String(body.displayName ?? body.display_name).trim();

	const { data, error } = await supabase.auth.signUp({
		email,
		password: String(body.password),
		options: {
			data: { display_name: displayName },
			emailRedirectTo: authCallbackUrl(context.request),
		},
	});

	if (error) {
		const message =
			error.message.toLowerCase().includes('already registered') ||
			error.message.toLowerCase().includes('already exists')
				? 'An account with this email may already exist. Try logging in or reset your password.'
				: error.message;

		if (wantsJson) {
			headers.set('Content-Type', 'application/json');
			return new Response(JSON.stringify({ ok: false, error: message }), { status: 400, headers });
		}
		return context.redirect(`/register/?error=${encodeURIComponent(message)}`);
	}

	if (data.session) {
		await supabase.auth.signOut();
	}

	const successUrl = `/auth/check-email/?email=${encodeURIComponent(email)}`;
	return context.redirect(successUrl);
};