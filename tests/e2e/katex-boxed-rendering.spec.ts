import { test, expect } from '@playwright/test';

const LESSON =
	'/quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a/';

type BoxMetrics = {
	text: string;
	contentW: number;
	fbox: { w: number; h: number; style: string } | null;
	edges: Record<string, boolean>;
};

async function measureBoxedBorder(
	locator: import('@playwright/test').Locator,
): Promise<BoxMetrics> {
	return locator.evaluate((el) => {
		const fbox = el.querySelector(
			'.katex-stretchy.fbox, .stretchy.fbox, span.fbox',
		) as HTMLElement | null;
		const content =
			el.querySelector('.katex-html .boxpad') ??
			el.querySelector('.katex-html .mord .boxpad') ??
			el.querySelector('.katex-html');
		const contentRect = content?.getBoundingClientRect() ?? el.getBoundingClientRect();
		const fboxRect = fbox?.getBoundingClientRect();
		const edges: Record<string, boolean> = {};
		if (fbox && fboxRect && fboxRect.width > 4 && fboxRect.height > 4) {
			const samples: [string, number, number][] = [
				['top', fboxRect.left + fboxRect.width / 2, fboxRect.top + 1],
				['bottom', fboxRect.left + fboxRect.width / 2, fboxRect.bottom - 1],
				['left', fboxRect.left + 1, fboxRect.top + fboxRect.height / 2],
				['right', fboxRect.right - 1, fboxRect.top + fboxRect.height / 2],
			];
			for (const [name, x, y] of samples) {
				const hit = document.elementFromPoint(x, y);
				edges[name] = hit === fbox || (hit != null && fbox.contains(hit));
			}
		}
		const fs = fbox ? getComputedStyle(fbox) : null;
		const borderSides =
			fbox && fs
				? {
						top: parseFloat(fs.borderTopWidth) > 0 && fs.borderTopStyle !== 'none',
						right: parseFloat(fs.borderRightWidth) > 0 && fs.borderRightStyle !== 'none',
						bottom:
							parseFloat(fs.borderBottomWidth) > 0 &&
							fs.borderBottomStyle !== 'none',
						left: parseFloat(fs.borderLeftWidth) > 0 && fs.borderLeftStyle !== 'none',
				  }
				: edges;
		return {
			text: el.textContent?.replace(/\s+/g, ' ').trim().slice(0, 50) ?? '',
			contentW: contentRect.width,
			fbox: fboxRect
				? {
						w: fboxRect.width,
						h: fboxRect.height,
						style: fs?.borderTopStyle ?? '',
				  }
				: null,
			edges: borderSides,
		};
	});
}

function assertFullBox(metrics: BoxMetrics, label: string) {
	expect(metrics.fbox, `${label}: missing fbox`).not.toBeNull();
	expect(metrics.fbox!.style, `${label}: no border`).not.toBe('none');
	expect(metrics.fbox!.w, `${label}: fbox too narrow (${metrics.fbox!.w}px)`).toBeGreaterThan(48);
	expect(
		metrics.fbox!.w / Math.max(metrics.contentW, 1),
		`${label}: fbox vs content width`,
	).toBeGreaterThan(0.35);
	expect(metrics.fbox!.h, `${label}: fbox too short`).toBeGreaterThan(12);
	for (const side of ['top', 'bottom', 'left', 'right'] as const) {
		expect(metrics.edges[side], `${label}: edge ${side}`).toBeTruthy();
	}
}

test.describe('KaTeX boxed rendering', () => {
	test.beforeEach(async ({ page }) => {
		await page.goto(LESSON, { waitUntil: 'domcontentloaded', timeout: 120_000 });
	});

	test('display boxed expressions have full rectangular borders', async ({ page }) => {
		const cases: { label: string; filter: RegExp }[] = [
			{ label: 'ad-bc=0', filter: /ad.?bc.?=.?0/ },
			{ label: 'det(B)=0', filter: /det.*B.*=.?0/ },
			{ label: '(A-λI)v=0', filter: /\(A.?−.?λI\)v.?=.?0/ },
			{ label: 'det(A-λI)=0', filter: /det.*A.?−.?λI.*=.?0/ },
			{ label: 'λ=2 or λ=3', filter: /λ.?=.?2.*λ.?=.?3/ },
		];

		for (const { label, filter } of cases) {
			const display = page.locator('.katex-display').filter({ hasText: filter }).first();
			await display.scrollIntoViewIfNeeded();
			await expect(display).toBeVisible({ timeout: 20_000 });
			const metrics = await measureBoxedBorder(display);
			assertFullBox(metrics, label);
		}
	});

	test('display boxed eigenvalues in §4.7.5', async ({ page }) => {
		await page.getByText('4.7.5 Find the eigenvalues', { exact: false }).first().scrollIntoViewIfNeeded();
		const display = page
			.locator('.katex-display')
			.filter({ hasText: /λ\s*=\s*\+i/ })
			.first();
		await expect(display).toBeVisible();
		assertFullBox(await measureBoxedBorder(display), 'R90 eigenvalues');
	});

	test('inline and ordinary display math still render', async ({ page }) => {
		const matrix = page
			.locator('.katex-display')
			.filter({ hasText: /begin\{pmatrix\}|pmatrix/ })
			.first();
		await matrix.scrollIntoViewIfNeeded();
		await expect(matrix.locator('.mtable').first()).toBeVisible();

		const inline = page.locator('p .katex').first();
		await inline.scrollIntoViewIfNeeded();
		await expect(inline).toBeVisible();
		const inlineH = await inline.boundingBox();
		expect(inlineH?.height ?? 0).toBeGreaterThan(8);
	});
});