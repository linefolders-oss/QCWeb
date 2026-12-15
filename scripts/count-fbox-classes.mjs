import { readFileSync } from 'fs';

const h = readFileSync(
	'dist/client/quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a/index.html',
	'utf8',
);
const a = (h.match(/katex-stretchy fbox/g) || []).length;
const b = (h.match(/stretchy fbox/g) || []).length;
const c = (h.match(/class="stretchy fbox"/g) || []).length;
console.log({ 'katex-stretchy fbox': a, 'stretchy fbox (any)': b, 'exact stretchy fbox': c });