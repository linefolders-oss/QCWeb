import type { APIRoute } from 'astro';
import { createSupabaseFromApiContext } from '../../../lib/supabase/server';
import { authCallbackUrl } from '../../../lib/auth/redirect';
import { validateEmail } from '../../../lib/auth/validation';

export const prerender = false;

export const POST: APIRoute = async (context) => {
	const headers = new Headers();
	const supabase = createSupabaseFromApiContext(context, headers);
	const fd = await context.request.formData();
	const email = String(fd.get('email') ?? '').trim().toLowerCase();

	const emailError = validateEmail(email);
	if (emailError) {
		return context.redirect(`/auth/check-email/?error=${encodeURIComponent(emailError)}`);
	}

	await supabase.auth.resend({
		type: 'signup',
		email,
		options: { emailRedirectTo: authCallbackUrl(context.request) },
	});

	return context.redirect(
		`/auth/check-email/?email=${encodeURIComponent(email)}&resent=1`,
	);
};