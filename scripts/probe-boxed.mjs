import { chromium } from 'playwright';

const LESSON =
	'/quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a/';
const base = process.env.QM_BASE_URL || 'https://qcweb-ef4j.onrender.com';

function fboxMetrics(el) {
	const fbox = el.querySelector('.stretchy.fbox, span.fbox');
	const dispRect = el.getBoundingClientRect();
	const fboxRect = fbox?.getBoundingClientRect();
	const dispStyle = getComputedStyle(el);
	const out = {
		text: el.textContent?.replace(/\s+/g, ' ').trim().slice(0, 60),
		disp: {
			w: dispRect.width,
			h: dispRect.height,
			ox: dispStyle.overflowX,
			oy: dispStyle.overflowY,
			scrollW: el.scrollWidth,
			clientW: el.clientWidth,
			scrollLeft: el.scrollLeft,
		},
		fbox: null,
		corners: null,
	};
	if (!fbox || !fboxRect) return out;
	const fs = getComputedStyle(fbox);
	out.fbox = {
		w: fboxRect.width,
		h: fboxRect.height,
		border: `${fs.borderTopWidth} ${fs.borderRightWidth} ${fs.borderBottomWidth} ${fs.borderLeftWidth}`,
		style: fs.borderTopStyle,
		display: fs.display,
		position: fs.position,
	};
	const pts = [
		['tl', fboxRect.left + 3, fboxRect.top + 3],
		['tr', fboxRect.right - 3, fboxRect.top + 3],
		['ml', fboxRect.left + 3, fboxRect.top + fboxRect.height / 2],
		['mr', fboxRect.right - 3, fboxRect.top + fboxRect.height / 2],
		['mid', fboxRect.left + fboxRect.width / 2, fboxRect.top + fboxRect.height / 2],
	];
	out.corners = Object.fromEntries(
		pts.map(([k, x, y]) => {
			const h = document.elementFromPoint(x, y);
			return [k, h === fbox || fbox.contains(h) ? 'fbox' : h?.className || h?.tagName];
		}),
	);
	return out;
}

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
await page.goto(`${base}${LESSON}`, {
	waitUntil: 'domcontentloaded',
	timeout: 120_000,
});

const report = await page.evaluate((fnSource) => {
	const fboxMetrics = new Function('el', `return (${fnSource})(el)`);
	const displays = [...document.querySelectorAll('.katex-display')];
	const withBox = displays.filter((d) => d.querySelector('.fbox, .stretchy.fbox'));
	const needles = ['ad−bc=0', 'ad-bc=0', 'det(B)=0', 'λ=2', 'det(A−λI)=0'];
	const picks = needles.map((needle) => {
		const el = withBox.find((d) => d.textContent?.includes(needle.replace('-', '−')));
		return el ? { needle, ...fboxMetrics(el) } : { needle, missing: true };
	});
	const narrow = withBox
		.map((el) => ({ ...fboxMetrics(el) }))
		.filter((x) => x.fbox && x.fbox.w < 20)
		.slice(0, 8);
	const cssSnippet = [...document.styleSheets]
		.map((ss) => {
			try {
				return [...ss.cssRules]
					.filter((r) => r.cssText?.includes('katex-display'))
					.map((r) => r.cssText)
					.join('\n');
			} catch {
				return '';
			}
		})
		.join('\n');
	const katexFbox = [...document.styleSheets]
		.map((ss) => {
			try {
				return [...ss.cssRules]
					.filter((r) => r.cssText?.includes('.fbox'))
					.map((r) => r.cssText)
					.slice(0, 3)
					.join('\n');
			} catch {
				return '';
			}
		})
		.join('\n');
	return {
		base: location.origin,
		totalBoxed: withBox.length,
		picks,
		narrowSamples: narrow,
		katexDisplayRules: cssSnippet.slice(0, 800),
		fboxRules: katexFbox.slice(0, 400),
	};
}, fboxMetrics.toString());

console.log(JSON.stringify(report, null, 2));

await browser.close();