#!/usr/bin/env node
import { runPythonScript } from './run-python.mjs';

const code = runPythonScript('sync-validate.py', process.argv.slice(2));
process.exit(code);