/**
 * Resolve a Python launcher for cross-platform npm scripts.
 */
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const _scriptsDir = join(dirname(fileURLToPath(import.meta.url)), '..');

const candidates = process.platform === 'win32' ? ['py', 'python', 'python3'] : ['python3', 'python'];

export function resolvePython() {
	for (const cmd of candidates) {
		const args = cmd === 'py' ? ['-3', '--version'] : ['--version'];
		const pyEnv = {
		...process.env,
		PYTHONUTF8: '1',
		PYTHONIOENCODING: 'utf-8',
	};
	const r = spawnSync(cmd, args, { encoding: 'utf8', windowsHide: true, env: pyEnv });
		if (r.status === 0) return cmd === 'py' ? { cmd: 'py', prefix: ['-3'] } : { cmd, prefix: [] };
	}
	return null;
}

export function runPythonScript(scriptRelPath, args = [], options = {}) {
	const py = resolvePython();
	if (!py) {
		console.error(
			'Python is not available. Install Python 3 and ensure `python` or `py` is on your PATH.',
		);
		process.exit(127);
	}
	const scriptPath = join(_scriptsDir, scriptRelPath);
	const spawnArgs = [...py.prefix, scriptPath, ...args];
	const env = {
		...process.env,
		PYTHONUTF8: '1',
		PYTHONIOENCODING: 'utf-8',
		...(options.env ?? {}),
	};
	const { env: _omit, ...rest } = options;
	const r = spawnSync(py.cmd, spawnArgs, {
		stdio: 'inherit',
		windowsHide: true,
		env,
		...rest,
	});
	return r.status ?? 1;
}