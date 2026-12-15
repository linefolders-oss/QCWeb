#!/usr/bin/env node
/**
 * rehype-katex nests katex@0.16 while the site bundles katex@0.19 CSS.
 * Remove nested copies so Node resolves the root katex for SSR/MDX builds.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const nested = [
	'node_modules/rehype-katex/node_modules/katex',
	'node_modules/micromark-extension-math/node_modules/katex',
];

for (const rel of nested) {
	const abs = path.join(root, rel);
	if (fs.existsSync(abs)) {
		fs.rmSync(abs, { recursive: true, force: true });
		console.log('removed nested', rel);
	}
}