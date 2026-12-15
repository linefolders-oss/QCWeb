import { readFileSync } from 'fs';

const h = readFileSync(
	'dist/client/quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a/index.html',
	'utf8',
);
const i = h.indexOf('boxed{ad-bc=0}');
const chunk = h.slice(i, i + 2500);
const m = chunk.match(/class="stretchy[^"]*"/);
console.log('class attr:', m?.[0]);
const m2 = chunk.match(/stretchy[^<]{0,120}/g);
console.log(m2?.slice(0, 3));