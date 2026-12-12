import { createBrowserClient } from '@supabase/ssr';
import { getSupabaseEnv } from './env';
import type { Database } from '../../types/database';

let browserClient: ReturnType<typeof createBrowserClient<Database>> | undefined;

export function createSupabaseBrowserClient() {
	if (typeof window === 'undefined') {
		throw new Error('createSupabaseBrowserClient() is for browser use only.');
	}
	if (!browserClient) {
		const { url, publishableKey } = getSupabaseEnv();
		browserClient = createBrowserClient<Database>(url, publishableKey);
	}
	return browserClient;
}