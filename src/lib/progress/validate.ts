import { isTrackableLessonId } from '../learning/trackable';

const LESSON_ID_MAX = 240;
const LESSON_ID_PATTERN = /^[a-z0-9]+(?:-[a-z0-9]+)*(?:\/[a-z0-9]+(?:-[a-z0-9]+)*)*$/;

export function parseLessonId(raw: unknown): string | null {
	if (typeof raw !== 'string') return null;
	const trimmed = raw.trim();
	if (!trimmed || trimmed.length > LESSON_ID_MAX) return null;
	if (!LESSON_ID_PATTERN.test(trimmed)) return null;
	if (!isTrackableLessonId(trimmed)) return null;
	return trimmed;
}