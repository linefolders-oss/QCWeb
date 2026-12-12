const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export type FieldErrors = Record<string, string>;

export function validateEmail(email: string): string | null {
	const normalized = email.trim();
	if (!normalized) return 'Email is required.';
	if (!EMAIL_RE.test(normalized)) return 'Enter a valid email address.';
	return null;
}

/** Align with Supabase project password policy; minimum 8 characters. */
export function validatePassword(password: string): string | null {
	if (!password) return 'Password is required.';
	if (password.length < 8) return 'Password must be at least 8 characters.';
	return null;
}

export function validateRegistration(input: {
	displayName: string;
	email: string;
	password: string;
	confirmPassword: string;
}): FieldErrors {
	const errors: FieldErrors = {};
	const displayName = input.displayName.trim();
	if (!displayName) errors.displayName = 'Display name is required.';
	else if (displayName.length > 120) errors.displayName = 'Display name must be 120 characters or fewer.';

	const emailError = validateEmail(input.email);
	if (emailError) errors.email = emailError;

	const passwordError = validatePassword(input.password);
	if (passwordError) errors.password = passwordError;

	if (input.password !== input.confirmPassword) {
		errors.confirmPassword = 'Passwords do not match.';
	}

	return errors;
}

export function validateLogin(input: { email: string; password: string }): FieldErrors {
	const errors: FieldErrors = {};
	const emailError = validateEmail(input.email);
	if (emailError) errors.email = emailError;
	if (!input.password) errors.password = 'Password is required.';
	return errors;
}