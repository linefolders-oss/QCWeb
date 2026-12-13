#!/usr/bin/env node
/**
 * npm run sync:content — forwards to scripts/sync-content.py (and --watch mode).
 */
import { runPythonScript } from './run-python.mjs';

const argv = process.argv.slice(2);
const code = runPythonScript('sync-content.py', argv);
process.exit(code);