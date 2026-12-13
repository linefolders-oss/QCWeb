#!/usr/bin/env node
/**
 * Compile MDX with remark-gfm, remark-math, rehype-katex; report MDX syntax and KaTeX issues.
 *
 * Usage:
 *   node scripts/audit/compile_mdx_check.mjs <file|dir>... [--json out.json] [--strict]
 *
 * --strict  Fail when any KaTeX strict-mode warning remains (default for CI).
 */
import { readFile, readdir, stat, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { compile } from '@mdx-js/mdx';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import katex from 'katex';

const args = process.argv.slice(2);
let jsonOut = null;
let strictMode = process.env.QM_MDX_CHECK_STRICT === '1';
const inputs = [];
for (let i = 0; i < args.length; i++) {
    if (args[i] === '--json') jsonOut = args[++i];
    else if (args[i] === '--strict') strictMode = true;
    else if (args[i] === '--no-strict') strictMode = false;
    else inputs.push(args[i]);
}

async function collect(p, out) {
    const s = await stat(p);
    if (s.isDirectory()) {
        for (const name of await readdir(p)) await collect(path.join(p, name), out);
    } else if (p.endsWith('.mdx')) {
        out.push(p);
    }
}

const DISPLAY_MATH_RE = /\$\$([\s\S]*?)\$\$/g;
const INLINE_MATH_RE = /(?<!\$)\$(?!\$)([^\n$]+?)\$(?!\$)/g;

/** @typedef {{ line: number, column: number, display: boolean, tex: string }} MathSpan */

/**
 * @param {string} source
 * @returns {MathSpan[]}
 */
function extractMathSpans(source) {
    /** @type {MathSpan[]} */
    const spans = [];
    const lineStarts = [0];
    for (let i = 0; i < source.length; i++) {
        if (source[i] === '\n') lineStarts.push(i + 1);
    }
    const posToLineCol = (index) => {
        let line = 0;
        while (line + 1 < lineStarts.length && lineStarts[line + 1] <= index) line += 1;
        return { line: line + 1, column: index - lineStarts[line] + 1 };
    };

    const pushMatches = (re, display) => {
        re.lastIndex = 0;
        let m;
        while ((m = re.exec(source)) !== null) {
            const tex = m[1].trim();
            const { line, column } = posToLineCol(m.index);
            spans.push({ line, column, display, tex });
        }
    };
    pushMatches(DISPLAY_MATH_RE, true);
    pushMatches(INLINE_MATH_RE, false);
    return spans.sort((a, b) => a.line - b.line || a.column - b.column);
}

/**
 * @param {string} tex
 * @param {boolean} displayMode
 */
function stripBlockquoteMath(tex) {
    return tex
        .split('\n')
        .map((line) => line.replace(/^\s*>\s?/, ''))
        .join('\n')
        .trim();
}

function katexCheck(tex, displayMode) {
    tex = stripBlockquoteMath(tex);
    /** @type {Array<{ code: string, message: string, unicode: string | null }>} */
    const warnings = [];
    /** @type {string | null} */
    let error = null;
    try {
        katex.renderToString(tex, {
            displayMode,
            throwOnError: true,
            strict: (code, message, token) => {
                const unicode =
                    token?.text && token.text.length === 1
                        ? `${token.text} (U+${token.text.charCodeAt(0).toString(16).toUpperCase().padStart(4, '0')})`
                        : null;
                warnings.push({ code, message, unicode });
                return 'warn';
            },
        });
    } catch (err) {
        const e = /** @type {Error} */ (err);
        error = e.message.split('\n')[0];
    }
    return { warnings, error };
}

const files = [];
for (const p of inputs) await collect(p, files);

const results = [];
let totalSyntaxErrors = 0;
let totalKatexErrors = 0;
let totalKatexWarnings = 0;
let affectedFiles = 0;

for (const file of files.sort()) {
    const source = await readFile(file, 'utf8');
    const row = {
        file,
        lesson: path.relative(process.cwd(), file).replace(/\\/g, '/'),
        compiled: false,
        syntax_error: null,
        katex_errors: [],
        katex_warnings: [],
    };

    try {
        const vf = await compile(
            { path: file, value: source },
            { remarkPlugins: [remarkGfm, remarkMath], rehypePlugins: [rehypeKatex] },
        );
        row.compiled = true;
        for (const m of vf.messages) {
            if (m.source === 'rehype-katex') {
                const cause =
                    m.cause instanceof Error ? ` — ${m.cause.message.split('\n')[0]}` : '';
                row.katex_errors.push({
                    line: m.line ?? null,
                    column: m.column ?? null,
                    expression: '',
                    message: `${String(m.reason).split('\n')[0]}${cause}`,
                    code: m.ruleId ?? 'katex',
                    unicode: null,
                });
            }
        }
    } catch (err) {
        row.syntax_error = `${err.line ?? '?'}:${err.column ?? '?'} ${String(err.reason ?? err.message).split('\n')[0]}`;
    }

    for (const span of extractMathSpans(source)) {
        const { warnings, error } = katexCheck(span.tex, span.display);
        if (error) {
            row.katex_errors.push({
                line: span.line,
                column: span.column,
                expression: span.tex.length > 120 ? `${span.tex.slice(0, 117)}...` : span.tex,
                message: error,
                code: 'parseError',
                unicode: null,
            });
        }
        for (const w of warnings) {
            row.katex_warnings.push({
                line: span.line,
                column: span.column,
                expression: span.tex.length > 120 ? `${span.tex.slice(0, 117)}...` : span.tex,
                message: w.message,
                code: w.code,
                unicode: w.unicode,
            });
        }
    }

    if (!row.compiled || row.syntax_error) totalSyntaxErrors += 1;
    totalKatexErrors += row.katex_errors.length;
    totalKatexWarnings += row.katex_warnings.length;
    const hasIssue =
        !row.compiled ||
        row.syntax_error ||
        row.katex_errors.length ||
        (strictMode && row.katex_warnings.length);
    if (hasIssue) affectedFiles += 1;
    results.push(row);
}

const failed = results.filter(
    (r) =>
        !r.compiled ||
        r.syntax_error ||
        r.katex_errors.length ||
        (strictMode && r.katex_warnings.length),
);

for (const r of failed) {
    console.log(`FAIL ${r.file}`);
    if (r.syntax_error) console.log(`  mdx: ${r.syntax_error}`);
    for (const k of r.katex_errors) {
        const loc = `${k.line}:${k.column}`;
        const expr = k.expression ? ` expr="${k.expression.replace(/"/g, "'")}"` : '';
        console.log(`  katex-error [${loc}]${expr} ${k.message}`);
    }
    for (const w of r.katex_warnings) {
        const loc = `${w.line}:${w.column}`;
        const uni = w.unicode ? ` char=${w.unicode}` : '';
        const expr = w.expression ? ` expr="${w.expression.replace(/"/g, "'")}"` : '';
        console.log(`  katex-warn [${loc}]${uni}${expr} ${w.message}`);
    }
}

console.log(
    `Compiled ${results.length} file(s). ` +
        `mdx_errors=${totalSyntaxErrors} katex_errors=${totalKatexErrors} ` +
        `katex_warnings=${totalKatexWarnings} affected_files=${affectedFiles}` +
        (strictMode ? ' (strict)' : ''),
);

const summary = {
    files_compiled: results.length,
    mdx_syntax_errors: totalSyntaxErrors,
    katex_render_errors: totalKatexErrors,
    katex_warnings: totalKatexWarnings,
    affected_files: affectedFiles,
    strict: strictMode,
    results,
};

if (jsonOut) await writeFile(jsonOut, JSON.stringify(summary, null, 2) + '\n', 'utf8');
process.exit(failed.length ? 1 : 0);