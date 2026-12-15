import { test, expect } from '@playwright/test';

const LESSON =
	'/quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a/';

test.describe('Core algorithms part A (production checks)', () => {
	test('boxed eigenvalue math keeps visible fbox border', async ({ page }) => {
		const base = process.env.QM_BASE_URL || 'http://127.0.0.1:4321';
		await page.goto(`${base}${LESSON}`, { waitUntil: 'domcontentloaded', timeout: 120_000 });
		await page
			.getByText('4.7.5 Find the eigenvalues', { exact: false })
			.first()
			.scrollIntoViewIfNeeded();
		const display = page
			.locator('.katex-display')
			.filter({ hasText: /λ=\s*\+i/ })
			.first();
		await expect(display).toBeVisible({ timeout: 30_000 });
		const box = await display.boundingBox();
		expect(box).not.toBeNull();
		expect(box!.width).toBeGreaterThan(40);
		expect(box!.height).toBeGreaterThan(20);
		const boxed = display.locator('.stretchy.fbox, .fbox').first();
		const border = await boxed.evaluate((el) => {
			const s = getComputedStyle(el as HTMLElement);
			return {
				borderTopWidth: s.borderTopWidth,
				borderTopStyle: s.borderTopStyle,
				overflowParent: (() => {
					let node = el.parentElement;
					while (node) {
						const cs = getComputedStyle(node);
						if (cs.overflowY === 'hidden' || cs.overflow === 'hidden') {
							return node.className;
						}
						node = node.parentElement;
					}
					return '';
				})(),
			};
		});
		expect(border.borderTopStyle).not.toBe('none');
	});

	test('matrix A embed canvas draws pixels', async ({ page }) => {
		const base = process.env.QM_BASE_URL || 'http://127.0.0.1:4321';
		await page.goto(`${base}${LESSON}`, { waitUntil: 'domcontentloaded', timeout: 120_000 });
		const frameEl = page.locator(
			'iframe[src*="first-matrix-eigenvectors.html"][src*="embed=1"]',
		);
		await frameEl.scrollIntoViewIfNeeded({ timeout: 60_000 });
		await page.waitForTimeout(2000);
		const iframe = page.frameLocator(
			'iframe[src*="first-matrix-eigenvectors.html"][src*="embed=1"]',
		);
		await iframe.locator('#plane').waitFor({ state: 'visible', timeout: 60_000 });
		const hasDrawing = await iframe.locator('#plane').evaluate((canvas) => {
			const c = canvas as HTMLCanvasElement;
			const rect = c.getBoundingClientRect();
			if (rect.width <= 40 || rect.height <= 40) {
				return { ok: false, reason: 'small-rect', rect: { w: rect.width, h: rect.height } };
			}
			const ctx = c.getContext('2d');
			if (!ctx || !c.width || !c.height) {
				return { ok: false, reason: 'no-ctx', w: c.width, h: c.height };
			}
			const data = ctx.getImageData(0, 0, c.width, c.height).data;
			let nonzero = 0;
			for (let i = 3; i < data.length; i += 4) {
				if (data[i] > 0) nonzero++;
			}
			return { ok: nonzero > 50, reason: 'pixels', nonzero, rect: { w: rect.width, h: rect.height } };
		});
		expect(hasDrawing.ok, JSON.stringify(hasDrawing)).toBeTruthy();
		await iframe.locator('#play').click();
		await page.waitForTimeout(600);
		const moved = await iframe.locator('#progress').inputValue();
		expect(Number(moved)).toBeGreaterThan(0);
	});

	test('quantum X gate embed animates', async ({ page }) => {
		const base = process.env.QM_BASE_URL || 'http://127.0.0.1:4321';
		await page.goto(`${base}${LESSON}`, { waitUntil: 'domcontentloaded', timeout: 120_000 });
		const frameEl = page.locator(
			'iframe[src*="quantum-x-gate.html"][src*="embed=1"]',
		);
		await frameEl.scrollIntoViewIfNeeded({ timeout: 60_000 });
		await page.waitForTimeout(2000);
		const iframe = page.frameLocator(
			'iframe[src*="quantum-x-gate.html"][src*="embed=1"]',
		);
		await iframe.locator('#plane').waitFor({ state: 'visible', timeout: 60_000 });
		const hasDrawing = await iframe.locator('#plane').evaluate((canvas) => {
			const c = canvas as HTMLCanvasElement;
			const rect = c.getBoundingClientRect();
			const ctx = c.getContext('2d');
			if (!ctx || rect.width <= 40) return false;
			const data = ctx.getImageData(0, 0, c.width, c.height).data;
			for (let i = 3; i < data.length; i += 16) {
				if (data[i] > 0) return true;
			}
			return false;
		});
		expect(hasDrawing).toBeTruthy();
		await iframe.locator('#play').click();
		await page.waitForTimeout(700);
		const pct = Number(await iframe.locator('#progress').inputValue());
		expect(pct).toBeGreaterThan(0);
	});
});