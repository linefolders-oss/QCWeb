import { createServerClient, parseCookieHeader, type CookieOptions } from '@supabase/ssr';
import type { AstroCookies, AstroGlobal } from 'astro';
import type { APIContext } from 'astro';
import { getSupabaseEnv } from './env';
import type { Database } from '../../types/database';

type CookieStore = AstroCookies | APIContext['cookies'];

function applyCookieOptions(options: CookieOptions): CookieOptions {
	const isProd = import.meta.env.PROD;
	return {
		path: '/',
		sameSite: 'lax',
		secure: isProd,
		httpOnly: true,
		...options,
	};
}

export function createSupabaseServerClient(options: {
	request: Request;
	cookies: CookieStore;
	responseHeaders?: Headers;
}) {
	const { url, publishableKey } = getSupabaseEnv();

	return createServerClient<Database>(url, publishableKey, {
		cookies: {
			getAll() {
				return parseCookieHeader(options.request.headers.get('Cookie') ?? '');
			},
			setAll(cookiesToSet, headers) {
				cookiesToSet.forEach(({ name, value, options: cookieOptions }) => {
					options.cookies.set(name, value, applyCookieOptions(cookieOptions ?? {}));
				});
				if (options.responseHeaders) {
					for (const [key, value] of Object.entries(headers)) {
						options.responseHeaders.set(key, value);
					}
				}
			},
		},
	});
}

export function createSupabaseFromAstro(
	astro: Pick<AstroGlobal, 'request' | 'cookies' | 'response'>,
) {
	return createSupabaseServerClient({
		request: astro.request,
		cookies: astro.cookies,
		responseHeaders: astro.response.headers,
	});
}

export function createSupabaseFromApiContext(context: APIContext, responseHeaders: Headers) {
	return createSupabaseServerClient({
		request: context.request,
		cookies: context.cookies,
		responseHeaders,
	});
}