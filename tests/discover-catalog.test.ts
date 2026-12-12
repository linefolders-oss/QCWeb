import { describe, expect, it } from 'vitest';
import {
	discoverCatalogFromDocsRoot,
	getTrackableLessonsByCourse,
} from '../src/lib/learning/discover-catalog';
import { getCourses } from '../src/lib/learning/catalog';

describe('catalogue discovery', () => {
	const discovery = discoverCatalogFromDocsRoot();

	it('discovers expected course totals from filesystem', () => {
		const byCourse = getTrackableLessonsByCourse(discovery);
		expect(byCourse.get('basic-mathematics')?.length).toBe(18);
		expect(byCourse.get('quantum-mechanics')?.length).toBe(38);
		expect(byCourse.get('supplementary')?.length).toBe(8);
		expect(discovery.lessons.length).toBe(64);
	});

	it('has no blocking validation errors', () => {
		const errors = discovery.issues.filter((i) => i.severity === 'error');
		expect(errors).toEqual([]);
	});

	it('is idempotent', () => {
		const second = discoverCatalogFromDocsRoot();
		expect(second.lessons.map((l) => l.id)).toEqual(discovery.lessons.map((l) => l.id));
	});

	it('matches dynamic course card counts', () => {
		const counts = Object.fromEntries(getCourses().map((c) => [c.id, c.lessonCount]));
		expect(counts['basic-mathematics']).toBe(18);
		expect(counts['quantum-mechanics']).toBe(38);
		expect(counts.supplementary).toBe(8);
	});
});