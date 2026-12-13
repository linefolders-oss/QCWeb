import { describe, expect, it } from 'vitest';
import { buildStarlightSidebar } from '../src/lib/navigation/build-starlight-sidebar';
import { discoverCatalogFromDocsRoot } from '../src/lib/learning/discover-catalog';

describe('dynamic Starlight sidebar', () => {
	const sidebar = buildStarlightSidebar();

	it('includes quantum mechanics with eight published modules in numeric order', () => {
		const qm = sidebar.find((i) => i.label === 'Quantum Mechanics');
		expect(qm).toBeDefined();
		expect(qm && 'items' in qm).toBe(true);
		const items = qm && 'items' in qm ? qm.items : [];
		const moduleLabels = items
			.filter((i) => 'items' in i && !('link' in i) && i.label?.startsWith('Module '))
			.map((i) => i.label);
		expect(moduleLabels[0]).toMatch(/^Module 01/);
		expect(moduleLabels[moduleLabels.length - 1]).toMatch(/^Module 08/);
		expect(moduleLabels.length).toBe(8);
		const nums = moduleLabels.map((l) => parseInt(l.match(/Module (\d+)/)?.[1] ?? '0', 10));
		for (let i = 1; i < nums.length; i++) {
			expect(nums[i]).toBeGreaterThan(nums[i - 1]);
		}
	});

	it('preserves legacy module labels from navigation catalog', () => {
		const qm = sidebar.find((i) => i.label === 'Quantum Mechanics');
		const items = qm && 'items' in qm ? qm.items : [];
		const m03 = items.find((i) => i.label === 'Module 03 — QC Foundations');
		expect(m03).toBeDefined();
	});

	it('does not reference module 09 without published lessons', () => {
		const qm = sidebar.find((i) => i.label === 'Quantum Mechanics');
		const items = qm && 'items' in qm ? qm.items : [];
		const m09 = items.some((i) => i.label?.includes('Module 09'));
		expect(m09).toBe(false);
	});

	it('catalog discovery unchanged for trackable lessons', () => {
		const discovery = discoverCatalogFromDocsRoot();
		expect(discovery.lessons.length).toBe(64);
	});
});