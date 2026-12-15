import katex from 'katex';

const s = katex.renderToString('\\boxed{ad-bc=0}', { displayMode: true, strict: false });
console.log('katex-stretchy', s.includes('katex-stretchy'));
console.log('stretchy fbox', s.includes('stretchy fbox'));
const i = s.indexOf('fbox');
console.log(s.slice(Math.max(0, i - 60), i + 160));