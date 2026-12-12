import type { APIRoute } from 'astro';
import { createSupabaseFromApiContext } from '../../../lib/supabase/server';
import { getOrigin } from '../../../lib/auth/redirect';
import { validateEmail } from '../../../lib/auth/validation';

export const prerender = false;

export const POST: APIRoute = async (context) => {
	const headers = new Headers();
	const supabase = createSupabaseFromApiContext(context, headers);
	const fd = await context.request.formData();
	const email = String(fd.get('email') ?? '').trim().toLowerCase();

	const emailError = validateEmail(email);
	if (emailError) {
		return context.redirect(`/auth/forgot-password/?error=${encodeURIComponent(emailError)}`);
	}

	const redirectTo = `${getOrigin(context.request)}/auth/reset-password/`;

	await supabase.auth.resetPasswordForEmail(email, { redirectTo });

	return context.redirect('/auth/forgot-password/?sent=1');
};