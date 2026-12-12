const DEFAULT_AFTER_LOGIN = '/account/';

/** Prevent open redirects — only same-origin relative paths. */
export function safeRedirectPath(raw: string | null | undefined, fallback = DEFAULT_AFTER_LOGIN): string {
	if (!raw) return fallback;
	const path = raw.trim();
	if (!path.startsWith('/') || path.startsWith('//') || path.includes('://')) {
		return fallback;
	}
	return path;
}

export function getOrigin(request: Request): string {
	const url = new URL(request.url);
	return url.origin;
}

export function authCallbackUrl(request: Request, path = '/auth/callback/'): string {
	return `${getOrigin(request)}${path}`;
}