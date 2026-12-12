import { describe, expect, it } from 'vitest';
import { isLessonIndexPath, lessonIdToUrl, pathnameToLessonId } from '../src/lib/learning/lesson-id';
import { courseSlugForLessonId, isTrackableLessonId } from '../src/lib/learning/trackable';
import { parseLessonId } from '../src/lib/progress/validate';

describe('lesson identification', () => {
	it('normalizes pathname to stable lesson id', () => {
		expect(pathnameToLessonId('/quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a/')).toBe(
			'quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a',
		);
		expect(lessonIdToUrl('basic-mathematics/summation')).toBe('/basic-mathematics/summation/');
	});

	it('excludes index and hub pages from tracking', () => {
		expect(isTrackableLessonId('')).toBe(false);
		expect(isTrackableLessonId('index')).toBe(false);
		expect(isTrackableLessonId('quantum-mechanics')).toBe(false);
		expect(isTrackableLessonId('quantum-mechanics/module-03-qc-foundations')).toBe(false);
		expect(isTrackableLessonId('basic-mathematics/essence-linear-algebra')).toBe(false);
		expect(isLessonIndexPath('quantum-mechanics/module-03-qc-foundations')).toBe(true);
	});

	it('excludes sample lesson demo', () => {
		expect(isTrackableLessonId('basic-mathematics/sample-lesson')).toBe(false);
	});

	it('associates lessons with courses', () => {
		expect(courseSlugForLessonId('basic-mathematics/essence-linear-algebra/01-vectors')).toBe(
			'basic-mathematics',
		);
		expect(courseSlugForLessonId('quantum-mechanics/module-01-pre-course/01-introduction-to-linear-algebra')).toBe(
			'quantum-mechanics',
		);
		expect(courseSlugForLessonId('quantum-mechanics/supplementary/glossary')).toBe('supplementary');
	});

	it('rejects unknown lesson ids in API validation', () => {
		expect(parseLessonId('not valid/chars!')).toBeNull();
		expect(parseLessonId('quantum-mechanics')).toBeNull();
		expect(
			parseLessonId('quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a'),
		).toBe('quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a');
	});
});