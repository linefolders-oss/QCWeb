import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { CatalogPlan } from './catalog-plan';
import type { CatalogManifest } from './catalog-manifest';
import { supabaseProjectLabel } from './catalog-safety';

export const CATALOG_PLAN_SCHEMA = 'qm-catalog-approved-plan';
export const CATALOG_PLAN_VERSION = 1;

export class CatalogPlanApprovalError extends Error {
	constructor(message: string) {
		super(message);
		this.name = 'CatalogPlanApprovalError';
	}
}

export type CatalogPlanSnapshot = {
	schema: typeof CATALOG_PLAN_SCHEMA;
	version: number;
	projectLabel: string;
	manifestLessonIds: string[];
	manifestFingerprint: string;
	operationDigest: string;
	allowArchive: boolean;
	archiveLessonIds: string[];
	deploymentConfirmation: string | null;
	blockingCount: number;
	lessonsToCreate: number;
	lessonsToUpdate: number;
	archiveCandidates: number;
};

function sha256(text: string): string {
	return createHash('sha256').update(text, 'utf8').digest('hex');
}

export function manifestFingerprint(manifest: CatalogManifest): string {
	return sha256(JSON.stringify({ lessonIds: manifest.lessonIds, courses: manifest.courseAssignments }));
}

export function buildCatalogPlanSnapshot(opts: {
	plan: CatalogPlan;
	manifest: CatalogManifest;
	supabaseUrl?: string;
	allowArchive: boolean;
	deploymentConfirmation: string | null;
}): CatalogPlanSnapshot {
	const archiveLessonIds = opts.plan.operations
		.filter((o) => o.opType === 'archive_candidate' && o.lessonId)
		.map((o) => o.lessonId as string)
		.sort();
	const opPayload = opts.plan.operations.map((o) => ({
		opType: o.opType,
		lessonId: o.lessonId,
		courseSlug: o.courseSlug,
		reason: o.reason,
	}));
	return {
		schema: CATALOG_PLAN_SCHEMA,
		version: CATALOG_PLAN_VERSION,
		projectLabel: supabaseProjectLabel(opts.supabaseUrl),
		manifestLessonIds: opts.manifest.lessonIds,
		manifestFingerprint: manifestFingerprint(opts.manifest),
		operationDigest: sha256(JSON.stringify(opPayload)),
		allowArchive: opts.allowArchive,
		archiveLessonIds,
		deploymentConfirmation: opts.deploymentConfirmation,
		blockingCount: opts.plan.blockingCount,
		lessonsToCreate: opts.plan.lessonsToCreate,
		lessonsToUpdate: opts.plan.lessonsToUpdate,
		archiveCandidates: opts.plan.archiveCandidates,
	};
}

export function fingerprintCatalogSnapshot(snapshot: CatalogPlanSnapshot): string {
	const { schema, version, ...rest } = snapshot;
	return sha256(JSON.stringify({ schema, version, ...rest }));
}

export function assertSafePlanPath(planPath: string, repoRoot: string): void {
	const resolved = resolve(planPath);
	const docs = resolve(repoRoot, 'src/content/docs');
	const pub = resolve(repoRoot, 'public');
	if (resolved.startsWith(docs) || resolved.startsWith(pub)) {
		throw new CatalogPlanApprovalError('Plan path cannot be inside production content directories');
	}
	if (!resolved.toLowerCase().endsWith('.json')) {
		throw new CatalogPlanApprovalError('Approved catalogue plan must be a .json file');
	}
}

export function saveApprovedCatalogPlan(
	path: string,
	snapshot: CatalogPlanSnapshot,
): void {
	const fingerprint = fingerprintCatalogSnapshot(snapshot);
	const doc = { ...snapshot, fingerprint };
	writeFileSync(path, JSON.stringify(doc, null, 2) + '\n', 'utf8');
}

export function loadApprovedCatalogPlan(path: string): CatalogPlanSnapshot & { fingerprint: string } {
	const data = JSON.parse(readFileSync(path, 'utf8')) as CatalogPlanSnapshot & { fingerprint: string };
	if (data.schema !== CATALOG_PLAN_SCHEMA) {
		throw new CatalogPlanApprovalError(`Unsupported schema: ${data.schema}`);
	}
	const fp = fingerprintCatalogSnapshot(data);
	if (data.fingerprint !== fp) {
		throw new CatalogPlanApprovalError('Corrupt catalogue plan file (fingerprint mismatch)');
	}
	return data;
}

export function verifyApprovedCatalogPlan(
	path: string,
	current: CatalogPlanSnapshot,
): void {
	const approved = loadApprovedCatalogPlan(path);
	const currentFp = fingerprintCatalogSnapshot(current);
	if (approved.fingerprint !== currentFp) {
		throw new CatalogPlanApprovalError(
			'Stale catalogue plan: manifest, database plan, deployment confirmation, or archive policy changed.',
		);
	}
	if (approved.blockingCount > 0) {
		throw new CatalogPlanApprovalError('Approved catalogue plan has blocking issues');
	}
	if (approved.allowArchive) {
		const approvedSet = new Set(approved.archiveLessonIds);
		for (const id of current.archiveLessonIds) {
			if (!approvedSet.has(id)) {
				throw new CatalogPlanApprovalError(
					`Archive policy mismatch: ${id} was not in the reviewed archive list`,
				);
			}
		}
	}
}