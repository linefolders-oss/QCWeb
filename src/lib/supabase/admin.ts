/**
 * Service-role Supabase client for catalogue sync scripts only — never import in browser or lesson UI.
 */
import { createClient } from '@supabase/supabase-js';
import type { Database } from '../../types/database';

export function createSupabaseAdminClient() {
	const url = process.env.PUBLIC_SUPABASE_URL;
	const serviceRoleKey = process.env.SUPABASE_SERVICE_ROLE_KEY;
	if (!url || !serviceRoleKey) {
		throw new Error(
			'Missing PUBLIC_SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY. Required for catalogue sync only.',
		);
	}
	return createClient<Database>(url, serviceRoleKey, {
		auth: { persistSession: false, autoRefreshToken: false },
	});
}