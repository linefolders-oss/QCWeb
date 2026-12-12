/**
 * Course and path metadata for the homepage and future Supabase lesson catalog.
 * Lesson counts exclude module/collection index pages and the site homepage.
 */

export type LearningPathLink = { label: string; href: string };

export type LearningPath = {
	id: string;
	title: string;
	description: string;
	links: LearningPathLink[];
};

export type CourseCard = {
	id: string;
	title: string;
	description: string;
	href: string;
	lessonCount: number;
	prerequisites: string;
};

import { discoverCatalogFromDocsRoot, getTrackableLessonsByCourse } from './discover-catalog';

const COURSE_DEFINITIONS: Omit<CourseCard, 'lessonCount'>[] = [
	{
		id: 'basic-mathematics',
		title: 'Basic Mathematics',
		description:
			'Vectors, summation, products and the full Essence of Linear Algebra track — recommended foundation for the quantum modules.',
		href: '/basic-mathematics/essence-linear-algebra/',
		prerequisites: 'Secondary-school algebra; no prior linear algebra required.',
	},
	{
		id: 'quantum-mechanics',
		title: 'Quantum Mechanics (IIT Delhi sequence)',
		description:
			'Eight modules from pre-course refresher through gates, circuits, QFT, phase estimation and Shor — with hundreds of embedded interactives.',
		href: '/quantum-mechanics/',
		prerequisites:
			'Recommended: Basic Mathematics and Module 01–02; you may explore Module 03+ once comfortable with vectors and complex numbers.',
	},
	{
		id: 'supplementary',
		title: 'Supplementary & reference',
		description:
			'Beginner-path notes, glossary, archival source maps and focused topics outside the numbered module sequence.',
		href: '/quantum-mechanics/supplementary/',
		prerequisites: 'Optional; use alongside the main course or for quick reference.',
	},
];

/** Trackable lesson counts derived from content discovery (not hardcoded). */
export function getLessonCountsByCourse(): Record<string, number> {
	const byCourse = getTrackableLessonsByCourse();
	const counts: Record<string, number> = {};
	for (const course of COURSE_DEFINITIONS) {
		counts[course.id] = byCourse.get(course.id)?.length ?? 0;
	}
	return counts;
}

export function getCourses(): CourseCard[] {
	const byCourse = getTrackableLessonsByCourse();
	return COURSE_DEFINITIONS.map((course) => ({
		...course,
		lessonCount: byCourse.get(course.id)?.length ?? 0,
	}));
}


export const LEARNING_PATHS: LearningPath[] = [
	{
		id: 'mathematical-foundations',
		title: 'Mathematical Foundations',
		description: 'Build the linear algebra and notation used throughout quantum computing.',
		links: [
			{ label: 'Essence of Linear Algebra (overview)', href: '/basic-mathematics/essence-linear-algebra/' },
			{ label: '01 — Vectors', href: '/basic-mathematics/essence-linear-algebra/01-vectors/' },
			{ label: 'Summation', href: '/basic-mathematics/summation/' },
			{ label: 'Products', href: '/basic-mathematics/products/' },
		],
	},
	{
		id: 'qc-foundations',
		title: 'Quantum Computing Foundations',
		description: 'Intuition, states, measurement, Bloch sphere and core gates.',
		links: [
			{ label: 'Why quantum computing? (supplementary)', href: '/quantum-mechanics/supplementary/why-quantum-computing/' },
			{ label: 'Module 02 — Linear algebra refresher', href: '/quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher/' },
			{ label: 'Module 03 — QC Foundations Part A', href: '/quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a/' },
			{ label: 'Bloch sphere notes', href: '/quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes/' },
			{ label: 'Module 04 — Gates and circuits', href: '/quantum-mechanics/module-04-qc-foundations-continued/gates-circuits/' },
		],
	},
	{
		id: 'quantum-algorithms',
		title: 'Quantum Algorithms',
		description: 'Deutsch, oracles, QFT, phase estimation, period finding and advanced circuits.',
		links: [
			{ label: 'Module 05 — Core Algorithms', href: '/quantum-mechanics/module-05-core-algorithms/' },
			{ label: 'Module 06 — Gates, Circuits and Algorithms', href: '/quantum-mechanics/module-06-gates-circuits-algorithms/' },
			{ label: 'Module 07 — QFT & phase estimation', href: '/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/' },
			{ label: 'Module 08 — Period finding & Shor', href: '/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/' },
		],
	},
	{
		id: 'supplementary',
		title: 'Supplementary Learning',
		description: 'Glossary, appendices, exercises and reference material.',
		links: [
			{ label: 'Supplementary index', href: '/quantum-mechanics/supplementary/' },
			{ label: 'Glossary', href: '/quantum-mechanics/supplementary/glossary/' },
			{ label: 'Using interactive lessons', href: '/quantum-mechanics/supplementary/using-interactive-lessons/' },
			{ label: 'Archival lecture sources', href: '/quantum-mechanics/supplementary/archival-lecture-sources/' },
		],
	},
];