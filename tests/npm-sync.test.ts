import { describe, expect, it } from 'vitest';
import { resolvePython } from '../scripts/npm/run-python.mjs';

describe('npm sync wrappers', () => {
	it('resolves a Python executable', () => {
		const py = resolvePython();
		expect(py).not.toBeNull();
	});
});