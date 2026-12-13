/**
 * Deployment route verification for catalogue apply (no auth bypass).
 */

import { createHash } from 'node:crypto';

export type DeploymentVerifyOptions = {
	baseUrl: string;
	lessonPaths: string[];
	/** Probe path that must not exist on the deployment (e.g. /__qm-missing-lesson-probe/). */
	missingProbePath?: string;
	/** Optional fragments expected in public HTML bodies (slug segment, title). */
	expectedBodyHints?: string[];
	timeoutMs?: number;
};

export type DeploymentVerifyResult = {
	baseUrl: string;
	checked: number;
	ok: number;
	failures: { path: string; status: number | null; reason: string }[];
	confirmationToken: string;
};

export class DeploymentVerifyError extends Error {
	constructor(message: string) {
		super(message);
		this.name = 'DeploymentVerifyError';
	}
}

function normalizeBase(url: string): string {
	return url.replace(/\/+$/, '');
}

function confirmationToken(parts: string[]): string {
	return createHash('sha256').update(parts.join('|'), 'utf8').digest('hex');
}

async function fetchProbe(
	url: string,
	timeoutMs: number,
	method: 'HEAD' | 'GET',
): Promise<{ status: number; bodySnippet: string }> {
	const controller = new AbortController();
	const t = setTimeout(() => controller.abort(), timeoutMs);
	try {
		const res = await fetch(url, {
			method,
			redirect: 'follow',
			signal: controller.signal,
			headers: method === 'GET' ? { Range: 'bytes=0-8191' } : undefined,
		});
		let bodySnippet = '';
		if (method === 'GET' && res.body) {
			const buf = await res.arrayBuffer();
			bodySnippet = new TextDecoder('utf-8', { fatal: false }).decode(buf.slice(0, 8192));
		}
		return { status: res.status, bodySnippet };
	} finally {
		clearTimeout(t);
	}
}

/** Detect middleware that returns identical auth responses for every path. */
export function authResponsesIndistinguishable(
	known: { status: number; bodySnippet: string },
	missing: { status: number; bodySnippet: string },
): boolean {
	if (known.status !== missing.status) return false;
	if (![401, 403].includes(known.status)) return false;
	return known.bodySnippet.length > 0 && known.bodySnippet === missing.bodySnippet;
}

/**
 * Verify lesson routes using status, optional body hints, and a missing-path control probe.
 * HTTP 401/403 alone is not sufficient — must differ from missing probe or include lesson hints.
 */
export async function verifyDeployedLessonRoutes(
	opts: DeploymentVerifyOptions,
): Promise<DeploymentVerifyResult> {
	const base = normalizeBase(opts.baseUrl);
	if (!base.startsWith('http://') && !base.startsWith('https://')) {
		throw new DeploymentVerifyError('Deployment base URL must be http(s)');
	}
	const timeout = opts.timeoutMs ?? 15000;
	const missingPath = opts.missingProbePath ?? '/__qm-catalog-missing-lesson-probe__/';
	const missingUrl = `${base}${missingPath.startsWith('/') ? missingPath : `/${missingPath}`}`;
	const missingProbe = await fetchProbe(missingUrl, timeout, 'GET');

	const failures: DeploymentVerifyResult['failures'] = [];
	let ok = 0;

	for (const path of opts.lessonPaths) {
		const url = `${base}${path.startsWith('/') ? path : `/${path}`}`;
		try {
			const head = await fetchProbe(url, timeout, 'HEAD');
			const get = await fetchProbe(url, timeout, 'GET');
			if (head.status === 404 || get.status === 404) {
				failures.push({ path, status: 404, reason: 'not_found' });
				continue;
			}
			if (get.status >= 200 && get.status < 400) {
				const hints = opts.expectedBodyHints ?? [];
				const genericHome =
					get.bodySnippet.includes('Quantum Mechanics Learning') &&
					!hints.some((h) => get.bodySnippet.includes(h));
				if (genericHome && hints.length > 0) {
					failures.push({ path, status: get.status, reason: 'generic_homepage_without_lesson_markers' });
					continue;
				}
				ok += 1;
				continue;
			}
			if ([401, 403].includes(get.status)) {
				if (authResponsesIndistinguishable(get, missingProbe)) {
					failures.push({
						path,
						status: get.status,
						reason: 'auth_middleware_indistinguishable_from_missing_route',
					});
					continue;
				}
				const hints = opts.expectedBodyHints ?? [];
				if (hints.some((h) => get.bodySnippet.includes(h))) {
					ok += 1;
					continue;
				}
				failures.push({
					path,
					status: get.status,
					reason: 'protected_route_without_lesson_body_hints',
				});
				continue;
			}
			failures.push({ path, status: get.status, reason: 'unexpected_status' });
		} catch (err) {
			failures.push({
				path,
				status: null,
				reason: err instanceof Error ? err.message : 'network_error',
			});
		}
	}

	const token = confirmationToken([
		base,
		String(ok),
		...opts.lessonPaths,
		missingProbe.bodySnippet.slice(0, 64),
		String(missingProbe.status),
	]);
	return {
		baseUrl: base,
		checked: opts.lessonPaths.length,
		ok,
		failures,
		confirmationToken: token,
	};
}

export function deploymentConfirmationFromEnv(): string | null {
	const explicit = process.env.QM_DEPLOYMENT_CONFIRMATION;
	if (explicit) return explicit;
	const base = process.env.QM_DEPLOYMENT_BASE_URL;
	return base ? normalizeBase(base) : null;
}

export function deploymentManifestFingerprint(opts: {
	commitSha?: string;
	lessonIds: string[];
	buildId?: string;
}): string {
	return confirmationToken([
		opts.commitSha ?? 'unknown-commit',
		opts.buildId ?? 'unknown-build',
		...opts.lessonIds.sort(),
	]);
}