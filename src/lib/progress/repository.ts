import type { SupabaseClient } from '@supabase/supabase-js';
import type { Database, LessonProgressRow } from '../../types/database';

export async function fetchActiveLessonId(
	supabase: SupabaseClient<Database>,
	lessonId: string,
): Promise<{ id: string } | null> {
	const { data, error } = await supabase
		.from('lessons')
		.select('id')
		.eq('id', lessonId)
		.eq('status', 'active')
		.maybeSingle();
	if (error || !data) return null;
	return data;
}

export async function recordLessonVisit(
	supabase: SupabaseClient<Database>,
	userId: string,
	lessonId: string,
): Promise<{ ok: true; progress: LessonProgressRow } | { ok: false; reason: 'unknown_lesson' | 'db_error' }> {
	const lesson = await fetchActiveLessonId(supabase, lessonId);
	if (!lesson) return { ok: false, reason: 'unknown_lesson' };

	const { data: existing, error: readError } = await supabase
		.from('lesson_progress')
		.select('*')
		.eq('user_id', userId)
		.eq('lesson_id', lessonId)
		.maybeSingle();

	if (readError) return { ok: false, reason: 'db_error' };

	const now = new Date().toISOString();

	if (!existing) {
		const { data: inserted, error: insertError } = await supabase
			.from('lesson_progress')
			.insert({
				user_id: userId,
				lesson_id: lessonId,
				first_accessed_at: now,
				last_accessed_at: now,
			})
			.select('*')
			.single();
		if (insertError || !inserted) return { ok: false, reason: 'db_error' };
		return { ok: true, progress: inserted };
	}

	const { data: updated, error: updateError } = await supabase
		.from('lesson_progress')
		.update({ last_accessed_at: now })
		.eq('id', existing.id)
		.select('*')
		.single();

	if (updateError || !updated) return { ok: false, reason: 'db_error' };
	return { ok: true, progress: updated };
}

export async function setLessonCompleted(
	supabase: SupabaseClient<Database>,
	userId: string,
	lessonId: string,
	completed: boolean,
): Promise<
	| { ok: true; progress: LessonProgressRow }
	| { ok: false; reason: 'unknown_lesson' | 'db_error' | 'no_progress' }
> {
	const lesson = await fetchActiveLessonId(supabase, lessonId);
	if (!lesson) return { ok: false, reason: 'unknown_lesson' };

	const now = new Date().toISOString();

	const { data: existing, error: readError } = await supabase
		.from('lesson_progress')
		.select('*')
		.eq('user_id', userId)
		.eq('lesson_id', lessonId)
		.maybeSingle();

	if (readError) return { ok: false, reason: 'db_error' };

	if (!existing) {
		if (!completed) return { ok: false, reason: 'no_progress' };
		const { data: inserted, error: insertError } = await supabase
			.from('lesson_progress')
			.insert({
				user_id: userId,
				lesson_id: lessonId,
				first_accessed_at: now,
				last_accessed_at: now,
				completed: true,
				completed_at: now,
			})
			.select('*')
			.single();
		if (insertError || !inserted) return { ok: false, reason: 'db_error' };
		return { ok: true, progress: inserted };
	}

	const { data: updated, error: updateError } = await supabase
		.from('lesson_progress')
		.update(
			completed
				? { completed: true, completed_at: now }
				: { completed: false, completed_at: null },
		)
		.eq('id', existing.id)
		.select('*')
		.single();

	if (updateError || !updated) return { ok: false, reason: 'db_error' };
	return { ok: true, progress: updated };
}

export async function fetchLessonProgressForUser(
	supabase: SupabaseClient<Database>,
	userId: string,
	lessonId?: string,
): Promise<LessonProgressRow[]> {
	let query = supabase.from('lesson_progress').select('*').eq('user_id', userId);
	if (lessonId) query = query.eq('lesson_id', lessonId);
	const { data, error } = await query;
	if (error || !data) return [];
	return data;
}