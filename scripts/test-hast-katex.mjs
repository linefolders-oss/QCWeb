import katex from 'katex';
import { fromHtmlIsomorphic } from 'hast-util-from-html-isomorphic';
import { toHtml } from 'hast-util-to-html';

const s = katex.renderToString('\\boxed{ad-bc=0}', { displayMode: true });
console.log('raw includes katex-stretchy', s.includes('katex-stretchy'));
const root = fromHtmlIsomorphic(s, { fragment: true });
const html = toHtml(root);
console.log('hast roundtrip katex-stretchy', html.includes('katex-stretchy'));
console.log('hast roundtrip stretchy fbox', html.includes('stretchy fbox'));
const i = html.indexOf('fbox');
console.log(html.slice(i - 50, i + 120));