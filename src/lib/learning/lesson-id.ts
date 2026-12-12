/**
 * Stable lesson identifiers for future PostgreSQL rows.
 * IDs match Starlight content slugs (no leading/trailing slashes).
 */
export function pathnameToLessonId(pathname: string): string {
	const trimmed = pathname.replace(/^\/+|\/+$/g, '');
	return trimmed;
}

export function lessonIdToUrl(lessonId: string): string {
	return `/${lessonId}/`;
}

/** Splash homepage and course/module index pages are not progress-tracked lessons. */
export function isLessonIndexPath(lessonId: string): boolean {
	if (!lessonId) return true;
	const last = lessonId.split('/').pop() ?? '';
	if (last === 'index') return true;
	if (lessonId === 'basic-mathematics/essence-linear-algebra') return true;
	if (lessonId === 'basic-mathematics/sample-lesson') return true;
	if (/^quantum-mechanics\/module-[^/]+$/.test(lessonId)) return true;
	if (lessonId === 'quantum-mechanics') return true;
	if (lessonId === 'quantum-mechanics/supplementary') return true;
	return false;
}