import { createRequire } from 'module';
import { fileURLToPath } from 'url';
import path from 'path';

const require = createRequire(
	path.join(path.dirname(fileURLToPath(import.meta.url)), '../node_modules/rehype-katex/lib/index.js'),
);
const k = require('katex');
console.log('resolved from rehype-katex:', k.version);
console.log(
	'boxed class',
	k.renderToString('\\boxed{1}', { displayMode: true }).includes('katex-stretchy'),
);