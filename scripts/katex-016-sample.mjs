import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const k016 = require('rehype-katex/node_modules/katex');
const s = k016.renderToString('\\boxed{ad-bc=0}', { displayMode: true });
console.log('0.16 katex-stretchy', s.includes('katex-stretchy'));
console.log('0.16 stretchy fbox', s.includes('stretchy fbox'));
const m = s.match(/class="[^"]*fbox[^"]*"/);
console.log('class', m?.[0]);