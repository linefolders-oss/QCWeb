/**
 * Deterministic local catalogue manifest from published docs (no Supabase).
 */
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, posix } from 'node:path';
import {
	discoverCatalogFromDocsRoot,
	type CatalogDiscoveryReport,
	type DiscoveredLesson,
} from './discover-catalog';
import { isLessonIndexPath } from './lesson-id';

export type CatalogManifestLesson = {
	courseId: string;
	lessonId: string;
	slug: string;
	path: string;
	title: string;
	sortOrder: number;
	trackProgress: boolean;
	sourceFile: string;
	moduleSegment: string | null;
	chapterSegment: string | null;
	publicationStatus: 'published';
};

export type CatalogManifest = {
	version: number;
	generatedFrom: 'src/content/docs';
	lessonCount: number;
	indexPagesExcluded: number;
	lessons: CatalogManifestLesson[];
	lessonIds: string[];
	courseAssignments: Record<string, string>;
	issues: CatalogDiscoveryReport['issues'];
};

function listAllDocRelPaths(docsRoot: string): string[] {
	const out: string[] = [];
	function walk(dir: string, rel: string) {
		for (const ent of readdirSync(dir, { withFileTypes: true })) {
			const r = rel ? posix.join(rel, ent.name) : ent.name;
			const abs = join(dir, ent.name);
			if (ent.isDirectory()) walk(abs, r);
			else if (/\.(md|mdx)$/i.test(ent.name)) out.push(r);
		}
	}
	walk(docsRoot, '');
	return out;
}

function segmentAfter(prefix: string, lessonId: string): string | null {
	if (!lessonId.startsWith(prefix)) return null;
	const rest = lessonId.slice(prefix.length);
	return rest.split('/')[0] || null;
}

function toManifestLesson(lesson: DiscoveredLesson): CatalogManifestLesson {
	return {
		courseId: lesson.courseSlug,
		lessonId: lesson.id,
		slug: lesson.id.split('/').pop() ?? lesson.id,
		path: lesson.path,
		title: lesson.title,
		sortOrder: lesson.sortOrder,
		trackProgress: lesson.trackProgress,
		sourceFile: lesson.sourceFile,
		moduleSegment: segmentAfter('quantum-mechanics/', lesson.id),
		chapterSegment: lesson.id.startsWith('basic-mathematics/essence-linear-algebra/')
			? segmentAfter('basic-mathematics/essence-linear-algebra/', lesson.id)
			: null,
		publicationStatus: 'published',
	};
}

export function buildCatalogManifest(docsRootPath?: string): CatalogManifest {
	const docsRoot = docsRootPath ?? join(process.cwd(), 'src', 'content', 'docs');
	const discovery = discoverCatalogFromDocsRoot(docsRoot);
	let indexPagesExcluded = 0;
	for (const rel of listAllDocRelPaths(docsRoot)) {
		const id = rel.replace(/\.(md|mdx)$/i, '').replace(/\\/g, '/');
		if (isLessonIndexPath(id)) indexPagesExcluded += 1;
	}
	const lessons = discovery.lessons.map(toManifestLesson);
	const courseAssignments: Record<string, string> = {};
	for (const l of lessons) {
		courseAssignments[l.lessonId] = l.courseId;
	}
	return {
		version: 1,
		generatedFrom: 'src/content/docs',
		lessonCount: lessons.length,
		indexPagesExcluded,
		lessons,
		lessonIds: lessons.map((l) => l.lessonId),
		courseAssignments,
		issues: discovery.issues,
	};
}

export function loadRegisteredLessonSlugs(repoRoot?: string): Set<string> {
	const root = repoRoot ?? process.cwd();
	const p = join(root, 'scripts/content_sync/registered_content_map.json');
	if (!existsSync(p)) return new Set();
	const data = JSON.parse(readFileSync(p, 'utf8')) as { entries?: { slug: string }[] };
	return new Set((data.entries ?? []).map((e) => e.slug));
}