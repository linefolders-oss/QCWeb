/**
 * Discovers trackable lessons from `src/content/docs` — single source of truth for catalogue sync.
 */
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, posix } from 'node:path';
import { courseSlugForLessonId, isTrackableLessonId } from './trackable';
import { lessonIdToUrl } from './lesson-id';

export type DiscoveredLesson = {
	id: string;
	courseSlug: string;
	title: string;
	path: string;
	sortOrder: number;
	trackProgress: boolean;
	sourceFile: string;
};

export type CatalogValidationIssue = {
	severity: 'error' | 'warning';
	code: string;
	message: string;
	lessonId?: string;
};

export type CatalogDiscoveryReport = {
	lessons: DiscoveredLesson[];
	issues: CatalogValidationIssue[];
};

function resolveDocsRoot(docsRootPath?: string): string {
	if (docsRootPath) return docsRootPath;
	return join(process.cwd(), 'src', 'content', 'docs');
}

function listDocFiles(dir: string, relativeDir = ''): { relPath: string; absPath: string }[] {
	const entries = readdirSync(dir, { withFileTypes: true });
	const files: { relPath: string; absPath: string }[] = [];
	for (const ent of entries) {
		const rel = relativeDir ? posix.join(relativeDir, ent.name) : ent.name;
		const abs = join(dir, ent.name);
		if (ent.isDirectory()) {
			files.push(...listDocFiles(abs, rel));
		} else if (/\.(md|mdx)$/i.test(ent.name)) {
			files.push({ relPath: rel, absPath: abs });
		}
	}
	return files;
}

function parseFrontmatter(raw: string): Record<string, unknown> {
	const match = raw.match(/^---\r?\n([\s\S]*?)\r?\n---/);
	if (!match) return {};
	const block = match[1];
	const result: Record<string, unknown> = {};
	for (const line of block.split(/\r?\n/)) {
		const titleMatch = line.match(/^title:\s*(.+)\s*$/);
		if (titleMatch) {
			let v = titleMatch[1].trim();
			if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) {
				v = v.slice(1, -1);
			}
			result.title = v;
			continue;
		}
		const orderMatch = line.match(/^\s+order:\s*(\d+)\s*$/);
		if (orderMatch) {
			const sidebar = (result.sidebar as Record<string, unknown>) ?? {};
			sidebar.order = Number(orderMatch[1]);
			result.sidebar = sidebar;
		}
		const trackMatch = line.match(/^learning:\s*$/);
		if (trackMatch) {
			result.learning = {};
		}
		const trackFalse = line.match(/^\s+trackProgress:\s*false\s*$/);
		if (trackFalse) {
			const learning = (result.learning as Record<string, unknown>) ?? {};
			learning.trackProgress = false;
			result.learning = learning;
		}
		const courseOverride = line.match(/^\s+courseId:\s*([a-z0-9-]+)\s*$/);
		if (courseOverride) {
			const learning = (result.learning as Record<string, unknown>) ?? {};
			learning.courseId = courseOverride[1];
			result.learning = learning;
		}
	}
	return result;
}

function lessonIdFromRelPath(relPath: string): string {
	return relPath.replace(/\.(md|mdx)$/i, '').replace(/\\/g, '/');
}

function defaultSortOrder(lessonId: string, frontmatter: Record<string, unknown>): number {
	const sidebar = frontmatter.sidebar as { order?: number } | undefined;
	if (typeof sidebar?.order === 'number') return sidebar.order;
	const base = lessonId.split('/').pop() ?? lessonId;
	const num = base.match(/^(\d+)/);
	if (num) return Number(num[1]);
	return 9999;
}

export function discoverCatalogFromDocsRoot(docsRootPath?: string): CatalogDiscoveryReport {
	const docsRoot = resolveDocsRoot(docsRootPath);
	const issues: CatalogValidationIssue[] = [];
	const lessons: DiscoveredLesson[] = [];
	const idsSeen = new Map<string, string>();
	const pathsSeen = new Map<string, string>();

	const docFiles = listDocFiles(docsRoot).sort((a, b) => a.relPath.localeCompare(b.relPath));
	for (const { relPath, absPath } of docFiles) {
		const lessonId = lessonIdFromRelPath(relPath);
		const raw = readFileSync(absPath, 'utf8');
		const fm = parseFrontmatter(raw);
		const learning = fm.learning as { trackProgress?: boolean; courseId?: string } | undefined;
		const explicitTrack = learning?.trackProgress !== false;
		const trackable = explicitTrack && isTrackableLessonId(lessonId);

		if (!trackable) continue;

		const courseSlug =
			(typeof learning?.courseId === 'string' && learning.courseId) ||
			courseSlugForLessonId(lessonId);
		if (!courseSlug) {
			issues.push({
				severity: 'error',
				code: 'missing_course',
				message: `No course association for lesson "${lessonId}"`,
				lessonId,
			});
			continue;
		}

		const title = typeof fm.title === 'string' ? fm.title.trim() : '';
		if (!title) {
			issues.push({
				severity: 'error',
				code: 'missing_title',
				message: `Missing title in frontmatter for "${lessonId}"`,
				lessonId,
			});
			continue;
		}

		const path = lessonIdToUrl(lessonId);
		const prevId = idsSeen.get(lessonId);
		if (prevId) {
			issues.push({
				severity: 'error',
				code: 'duplicate_lesson_id',
				message: `Duplicate lesson id "${lessonId}" (${prevId} and ${relPath})`,
				lessonId,
			});
		} else {
			idsSeen.set(lessonId, relPath);
		}

		const prevPath = pathsSeen.get(path);
		if (prevPath) {
			issues.push({
				severity: 'error',
				code: 'duplicate_path',
				message: `Duplicate canonical path ${path}`,
				lessonId,
			});
		} else {
			pathsSeen.set(path, lessonId);
		}

		lessons.push({
			id: lessonId,
			courseSlug,
			title,
			path,
			sortOrder: defaultSortOrder(lessonId, fm),
			trackProgress: true,
			sourceFile: relPath.replace(/\\/g, '/'),
		});
	}

	lessons.sort((a, b) => {
		if (a.courseSlug !== b.courseSlug) return a.courseSlug.localeCompare(b.courseSlug);
		if (a.sortOrder !== b.sortOrder) return a.sortOrder - b.sortOrder;
		return a.id.localeCompare(b.id);
	});

	return { lessons, issues };
}

export function getTrackableLessonsByCourse(
	discovery: CatalogDiscoveryReport = discoverCatalogFromDocsRoot(),
): Map<string, DiscoveredLesson[]> {
	const map = new Map<string, DiscoveredLesson[]>();
	for (const lesson of discovery.lessons) {
		const list = map.get(lesson.courseSlug) ?? [];
		list.push(lesson);
		map.set(lesson.courseSlug, list);
	}
	return map;
}

export function getRepoDocsRoot(): string {
	return resolveDocsRoot();
}