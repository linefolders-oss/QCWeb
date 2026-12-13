import { describe, expect, it } from 'vitest';
import { mkdtempSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import {
	buildCatalogPlanSnapshot,
	fingerprintCatalogSnapshot,
	saveApprovedCatalogPlan,
	verifyApprovedCatalogPlan,
	CatalogPlanApprovalError,
} from '../src/lib/learning/catalog-plan-approval';
import type { CatalogPlan } from '../src/lib/learning/catalog-plan';
import { buildCatalogManifest } from '../src/lib/learning/catalog-manifest';

describe('catalogue plan approval', () => {
	it('rejects stale catalogue plan', () => {
		const manifest = buildCatalogManifest();
		const plan: CatalogPlan = {
			discovery: { lessons: [], issues: [] },
			manifestLessonIds: manifest.lessonIds,
			operations: [],
			blockingCount: 0,
			coursesToCreate: 0,
			lessonsToCreate: 0,
			lessonsToUpdate: 0,
			lessonsUnchanged: 64,
			archiveCandidates: 0,
			databaseLessonCount: 64,
			incompleteDatabaseRead: false,
		};
		const snap = buildCatalogPlanSnapshot({
			plan,
			manifest,
			allowArchive: false,
			deploymentConfirmation: 'https://example.test|1|',
		});
		const dir = mkdtempSync(join(tmpdir(), 'qm-plan-'));
		const path = join(dir, 'plan.json');
		saveApprovedCatalogPlan(path, snap);
		const changed = buildCatalogPlanSnapshot({
			plan: { ...plan, lessonsToCreate: 1 },
			manifest,
			allowArchive: false,
			deploymentConfirmation: 'https://example.test|1|',
		});
		expect(() => verifyApprovedCatalogPlan(path, changed)).toThrow(CatalogPlanApprovalError);
		expect(fingerprintCatalogSnapshot(snap)).toBe(
			JSON.parse(readFileSync(path, 'utf8')).fingerprint,
		);
	});
});