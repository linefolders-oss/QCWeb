import { isLessonIndexPath } from './lesson-id';

/** Lesson IDs excluded from progress tracking (demos, drafts). */
const EXCLUDED_LESSON_IDS = new Set<string>(['basic-mathematics/sample-lesson']);

/**
 * Whether this content slug should record visits and show progress UI.
 * Uses stable Starlight `id` (content path without extension).
 */
export function isTrackableLessonId(lessonId: string): boolean {
	if (!lessonId || lessonId === 'index') return false;
	if (isLessonIndexPath(lessonId)) return false;
	if (EXCLUDED_LESSON_IDS.has(lessonId)) return false;
	return true;
}

/** Maps a trackable lesson slug to a course `slug` in `courses`. */
export function courseSlugForLessonId(lessonId: string): string | null {
	if (!isTrackableLessonId(lessonId)) return null;
	if (lessonId.startsWith('basic-mathematics/')) return 'basic-mathematics';
	if (lessonId.startsWith('quantum-mechanics/supplementary/')) return 'supplementary';
	if (lessonId.startsWith('quantum-mechanics/')) return 'quantum-mechanics';
	return null;
}