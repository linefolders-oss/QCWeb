import type { User } from '@supabase/supabase-js';
import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database, Profile } from '../../types/database';

export type AuthUser = User;

export function isEmailVerified(user: User): boolean {
	return Boolean(user.email_confirmed_at);
}

export async function getAuthenticatedUser(
	supabase: SupabaseClient<Database>,
): Promise<{ user: User | null; error: string | null }> {
	const { data, error } = await supabase.auth.getUser();
	if (error || !data.user) {
		return { user: null, error: error?.message ?? null };
	}
	return { user: data.user, error: null };
}

export async function fetchProfile(
	supabase: SupabaseClient<Database>,
	userId: string,
): Promise<Profile | null> {
	const { data, error } = await supabase.from('profiles').select('*').eq('id', userId).maybeSingle();
	if (error || !data) return null;
	return data;
}