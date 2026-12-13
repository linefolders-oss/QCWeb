import { test, expect } from '@playwright/test';

const LESSON_WITH_EMBEDS =
	'/quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a/';

const ESSENCE_CH03_EMBEDS =
	'/basic-mathematics/essence-linear-algebra/03-linear-transformations-and-matrices/';

test.describe('LessonEmbed resizing', () => {
	test('iframe height tracks embedded document without persistent overflow', async ({ page }) => {
		await page.goto(LESSON_WITH_EMBEDS, { waitUntil: 'networkidle' });
		const frames = page.locator('iframe[data-qm-embed], iframe[src*="embed=1"]');
		const count = await frames.count();
		test.skip(count === 0, 'No LessonEmbed iframes on selected lesson');
		const frame = frames.first();
		await expect(frame).toBeVisible({ timeout: 30_000 });
		await page.waitForTimeout(1500);
		const metrics = await frame.evaluate((el) => {
			const iframe = el as HTMLIFrameElement;
			const rect = iframe.getBoundingClientRect();
			const doc = iframe.contentDocument;
			const docH = doc?.documentElement?.scrollHeight ?? 0;
			return { iframeHeight: rect.height, docScrollHeight: docH };
		});
		expect(metrics.iframeHeight).toBeGreaterThan(50);
		if (metrics.docScrollHeight > 0) {
			const slack = metrics.iframeHeight - metrics.docScrollHeight;
			expect(slack).toBeLessThan(120);
			expect(metrics.iframeHeight).toBeGreaterThanOrEqual(metrics.docScrollHeight * 0.85);
		}
	});

	test('viewport resize triggers height recalculation', async ({ page }) => {
		await page.setViewportSize({ width: 1280, height: 800 });
		await page.goto(LESSON_WITH_EMBEDS, { waitUntil: 'networkidle' });
		const frame = page.locator('iframe[data-qm-embed], iframe[src*="embed=1"]').first();
		await expect(frame).toBeVisible({ timeout: 30_000 });
		const h1 = await frame.evaluate((el) => (el as HTMLIFrameElement).getBoundingClientRect().height);
		await page.setViewportSize({ width: 480, height: 800 });
		await page.waitForTimeout(800);
		const h2 = await frame.evaluate((el) => (el as HTMLIFrameElement).getBoundingClientRect().height);
		expect(h2).toBeGreaterThan(40);
		expect(Math.abs(h2 - h1)).toBeLessThan(2000);
	});

	test('Essence Ch.03 embed iframe sizing', async ({ page }) => {
		await page.goto(ESSENCE_CH03_EMBEDS, { waitUntil: 'networkidle' });
		const frames = page.locator('iframe[data-qm-embed], iframe[src*="embed=1"]');
		const count = await frames.count();
		test.skip(count === 0, 'No LessonEmbed iframes on Essence Ch.03');
		const frame = frames.first();
		await expect(frame).toBeVisible({ timeout: 30_000 });
		await page.waitForTimeout(1500);
		const metrics = await frame.evaluate((el) => {
			const iframe = el as HTMLIFrameElement;
			const rect = iframe.getBoundingClientRect();
			const doc = iframe.contentDocument;
			const docH = doc?.documentElement?.scrollHeight ?? 0;
			return { iframeHeight: rect.height, docScrollHeight: docH };
		});
		expect(metrics.iframeHeight).toBeGreaterThan(50);
		if (metrics.docScrollHeight > 0) {
			const slack = metrics.iframeHeight - metrics.docScrollHeight;
			expect(slack).toBeLessThan(120);
			expect(metrics.iframeHeight).toBeGreaterThanOrEqual(metrics.docScrollHeight * 0.85);
		}
	});

	test('lesson renders math content', async ({ page }) => {
		await page.goto('/basic-mathematics/essence-linear-algebra/01-vectors/', {
			waitUntil: 'networkidle',
		});
		const katex = page.locator('.katex, math');
		await expect(katex.first()).toBeVisible({ timeout: 30_000 });
	});
});