/**
 * Starlight sidebar from published `src/content/docs` only (no external workspaces).
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join, posix } from 'node:path';

type SidebarItem =
	| { label: string; link: string }
	| { label: string; items: SidebarItem[] }
	| { label: string; autogenerate: { directory: string; collapsed?: boolean } };

type NavigationCatalog = {
	version: number;
	quantum_mechanics_overview: string;
	quantum_mechanics_overview_path: string;
	supplementary_group_label: string;
	module_labels: Record<string, string>;
};

type RegisteredMap = {
	entries?: { slug: string; module_title?: string }[];
};

function repoRoot(): string {
	return process.cwd();
}

function loadNavigationCatalog(): NavigationCatalog {
	const path = join(repoRoot(), 'scripts/content_sync/navigation_catalog.json');
	return JSON.parse(readFileSync(path, 'utf8')) as NavigationCatalog;
}

function loadRegisteredModules(): Map<string, string> {
	const path = join(repoRoot(), 'scripts/content_sync/registered_content_map.json');
	if (!existsSync(path)) return new Map();
	const data = JSON.parse(readFileSync(path, 'utf8')) as RegisteredMap;
	const map = new Map<string, string>();
	for (const e of data.entries ?? []) {
		const slug = e.slug;
		const mod = slug.match(/^(quantum-mechanics\/module-\d+[^/]*)/);
		if (mod && e.module_title) map.set(mod[1], e.module_title);
	}
	return map;
}

function docsRoot(): string {
	return join(repoRoot(), 'src', 'content', 'docs');
}

function hasPublishedLessonContent(moduleDir: string): boolean {
	if (!existsSync(moduleDir)) return false;
	const stack = [moduleDir];
	while (stack.length) {
		const dir = stack.pop()!;
		for (const ent of readdirSync(dir, { withFileTypes: true })) {
			const abs = join(dir, ent.name);
			if (ent.isDirectory()) {
				stack.push(abs);
			} else if (/\.(md|mdx)$/i.test(ent.name)) {
				const base = ent.name.replace(/\.(md|mdx)$/i, '');
				if (base !== 'index') return true;
			}
		}
	}
	return false;
}

function moduleNumberFromDirName(name: string): number {
	const m = name.match(/^module-(\d+)/i);
	return m ? parseInt(m[1], 10) : 9999;
}

function labelForModule(dirRel: string, catalog: NavigationCatalog, registered: Map<string, string>): string {
	if (catalog.module_labels[dirRel]) return catalog.module_labels[dirRel];
	if (registered.has(dirRel)) return registered.get(dirRel)!;
	const slugPart = dirRel.split('/').pop() ?? dirRel;
	return slugPart.replace(/-/g, ' ').replace(/^module (\d+)/i, 'Module $1 —');
}

function discoverQmModules(catalog: NavigationCatalog, registered: Map<string, string>): SidebarItem[] {
	const qmRoot = join(docsRoot(), 'quantum-mechanics');
	if (!existsSync(qmRoot)) return [];

	const dirs: { num: number; dirRel: string }[] = [];
	for (const ent of readdirSync(qmRoot, { withFileTypes: true })) {
		if (!ent.isDirectory() || !/^module-\d+/i.test(ent.name)) continue;
		const abs = join(qmRoot, ent.name);
		if (!hasPublishedLessonContent(abs)) continue;
		const dirRel = posix.join('quantum-mechanics', ent.name);
		dirs.push({ num: moduleNumberFromDirName(ent.name), dirRel });
	}
	dirs.sort((a, b) => a.num - b.num);

	return dirs.map(({ dirRel }) => ({
		label: labelForModule(dirRel, catalog, registered),
		items: [{ autogenerate: { directory: dirRel } }],
	}));
}

function optionalLink(relPath: string, label: string): SidebarItem | null {
	const abs = join(docsRoot(), relPath.replace(/\//g, join.sep));
	const md = abs + '.md';
	const mdx = abs + '.mdx';
	if (existsSync(md) || existsSync(mdx)) return { label, link: `/${relPath}/` };
	return null;
}

/** Build Starlight sidebar configuration (repository-local only). */
export function buildStarlightSidebar(): SidebarItem[] {
	const catalog = loadNavigationCatalog();
	const registered = loadRegisteredModules();

	const basicMath: SidebarItem[] = [
		{
			label: 'Essence of Linear Algebra',
			items: [
				{
					autogenerate: {
						directory: 'basic-mathematics/essence-linear-algebra',
					},
				},
			],
		},
	];
	const summation = optionalLink('basic-mathematics/summation', 'Summation');
	const products = optionalLink('basic-mathematics/products', 'Products');
	if (summation) basicMath.push(summation);
	if (products) basicMath.push(products);

	const qmItems: SidebarItem[] = [
		{ label: catalog.quantum_mechanics_overview, link: catalog.quantum_mechanics_overview_path },
		...discoverQmModules(catalog, registered),
	];
	if (existsSync(join(docsRoot(), 'quantum-mechanics/supplementary'))) {
		qmItems.push({
			label: catalog.supplementary_group_label,
			items: [{ autogenerate: { directory: 'quantum-mechanics/supplementary' } }],
		});
	}

	return [
		{ label: 'Home', link: '/' },
		{ label: 'Basic Mathematics', items: basicMath },
		{ label: 'Quantum Mechanics', items: qmItems },
	];
}