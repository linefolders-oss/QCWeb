import type { APIRoute } from 'astro';
import { createSupabaseFromApiContext } from '../../../lib/supabase/server';
import { validatePassword } from '../../../lib/auth/validation';

export const prerender = false;

export const POST: APIRoute = async (context) => {
	const headers = new Headers();
	const supabase = createSupabaseFromApiContext(context, headers);
	const fd = await context.request.formData();
	const password = String(fd.get('password') ?? '');
	const confirm = String(fd.get('confirmPassword') ?? '');

	const passwordError = validatePassword(password);
	if (passwordError) {
		return context.redirect(`/auth/reset-password/?error=${encodeURIComponent(passwordError)}`);
	}
	if (password !== confirm) {
		return context.redirect(
			`/auth/reset-password/?error=${encodeURIComponent('Passwords do not match.')}`,
		);
	}

	const { error } = await supabase.auth.updateUser({ password });
	if (error) {
		return context.redirect(`/auth/reset-password/?error=${encodeURIComponent(error.message)}`);
	}

	return context.redirect('/auth/reset-password/?success=1');
};