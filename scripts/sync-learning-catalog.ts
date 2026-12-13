#!/usr/bin/env npx tsx
/**
 * Catalogue discovery (local) and optional Supabase synchronization.
 *
 * Safe default: local report only — no database connection.
 * Database writes require --apply and QM_CATALOG_ALLOW_PRODUCTION_APPLY=1.
 *
 * Exit codes: 0 success, 1 validation/plan/apply error, 2 invalid CLI options.
 */
import { readFileSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { discoverCatalogFromDocsRoot } from '../src/lib/learning/discover-catalog';
import { buildCatalogManifest } from '../src/lib/learning/catalog-manifest';
import { planCatalogSync } from '../src/lib/learning/catalog-plan';
import { syncCatalogToDatabase } from '../src/lib/learning/sync-catalog';
import {
	assertCatalogApplyAllowed,
	CatalogApplyError,
	supabaseProjectLabel,
} from '../src/lib/learning/catalog-safety';
import { createSupabaseAdminClient } from '../src/lib/supabase/admin';
import {
	assertSafePlanPath,
	buildCatalogPlanSnapshot,
	CatalogPlanApprovalError,
	saveApprovedCatalogPlan,
	verifyApprovedCatalogPlan,
} from '../src/lib/learning/catalog-plan-approval';
import {
	deploymentConfirmationFromEnv,
	verifyDeployedLessonRoutes,
} from '../src/lib/learning/catalog-deployment';

const repoRoot = join(dirname(fileURLToPath(import.meta.url)), '..');
const envPath = join(repoRoot, '.env');
if (existsSync(envPath)) {
	for (const line of readFileSync(envPath, 'utf8').split(/\r?\n/)) {
		const m = line.match(/^([^#=]+)=(.*)$/);
		if (!m) continue;
		const key = m[1].trim().replace(/^\uFEFF/, '');
		if (!process.env[key]) process.env[key] = m[2].trim();
	}
}

type CliMode = 'local' | 'dry-run' | 'report' | 'apply';

function parseArgv(argv: string[]): {
	localOnly: boolean;
	json: boolean;
	dryRun: boolean;
	report: boolean;
	apply: boolean;
	allowArchive: boolean;
	savePlan: string | null;
	approvedPlan: string | null;
	verifyDeployment: boolean;
	archiveLessonIds: string[];
} {
	const flags = new Set(argv.filter((a) => a.startsWith('--')));
	let savePlan: string | null = null;
	let approvedPlan: string | null = null;
	const archiveLessonIds: string[] = [];
	for (let i = 0; i < argv.length; i++) {
		if (argv[i] === '--save-plan' && argv[i + 1]) savePlan = argv[++i];
		if (argv[i] === '--approved-plan' && argv[i + 1]) approvedPlan = argv[++i];
		if (argv[i] === '--archive-lesson' && argv[i + 1]) archiveLessonIds.push(argv[++i]);
	}
	if (flags.has('--local-only') && flags.has('--apply')) {
		console.error('Cannot combine --local-only with --apply.');
		process.exit(2);
	}
	if (flags.has('--apply') && flags.has('--dry-run')) {
		console.error('Cannot combine --apply with --dry-run.');
		process.exit(2);
	}
	const apply = flags.has('--apply');
	const localOnly = flags.has('--local-only');
	const dryRun = flags.has('--dry-run');
	const report = flags.has('--report');
	const json = flags.has('--json');
	const allowArchive = flags.has('--allow-archive') || archiveLessonIds.length > 0;
	return {
		localOnly,
		json,
		dryRun,
		report,
		apply,
		allowArchive,
		savePlan,
		approvedPlan,
		verifyDeployment: flags.has('--verify-deployment'),
		archiveLessonIds,
	};
}

function resolveMode(flags: ReturnType<typeof parseArgv>): CliMode {
	if (flags.localOnly) return 'local';
	if (flags.apply) return 'apply';
	if (flags.dryRun) return 'dry-run';
	if (flags.report) return 'report';
	return 'local';
}

function publishedModuleCount(discovery: ReturnType<typeof discoverCatalogFromDocsRoot>): number {
	const modules = new Set<string>();
	for (const lesson of discovery.lessons) {
		const m = lesson.id.match(/^quantum-mechanics\/(module-[^/]+)\//);
		if (m) modules.add(m[1]);
	}
	return modules.size;
}

function printHumanReport(opts: {
	mode: CliMode;
	dbLabel: string;
	discovery: ReturnType<typeof discoverCatalogFromDocsRoot>;
	manifest: ReturnType<typeof buildCatalogManifest>;
	plan?: Awaited<ReturnType<typeof planCatalogSync>>;
	sync?: Awaited<ReturnType<typeof syncCatalogToDatabase>>;
}) {
	const { mode, dbLabel, discovery, manifest, plan, sync } = opts;
	const modeLabel =
		mode === 'local'
			? 'LOCAL ONLY'
			: mode === 'dry-run'
				? 'DRY RUN'
				: mode === 'apply'
					? 'APPLY'
					: 'REPORT';
	const lines = [
		'============================================================',
		'QUANTUM MECHANICS CATALOGUE SYNCHRONIZATION',
		'============================================================',
		'',
		`Mode                     : ${modeLabel}`,
		`Database target          : ${mode === 'local' ? '(not connected)' : dbLabel}`,
		'',
		`Published modules        : ${publishedModuleCount(discovery)}`,
		`Published trackable      : ${discovery.lessons.length}`,
		`Excluded index pages     : ${manifest.indexPagesExcluded}`,
		'',
	];
	if (plan) {
		lines.push(
			`Courses to create        : ${plan.coursesToCreate}`,
			`Lessons to create        : ${plan.lessonsToCreate}`,
			`Lessons to update        : ${plan.lessonsToUpdate}`,
			`Unchanged lessons        : ${plan.lessonsUnchanged}`,
			`Archive candidates       : ${plan.archiveCandidates}`,
			`Protected records        : ${plan.operations.filter((o) => o.opType === 'protected_existing').length}`,
			`Conflicts                : ${plan.operations.filter((o) => o.opType === 'conflict').length}`,
			'',
		);
	}
	const writes =
		mode === 'apply' && sync
			? sync.lessonsAdded + sync.lessonsUpdated + sync.lessonsArchived + sync.coursesUpserted
			: 0;
	lines.push(
		`Database writes          : ${writes}`,
		'Existing progress        : Protected',
		'',
		'============================================================',
	);
	console.log(lines.join('\n'));
}

async function main() {
	const flags = parseArgv(process.argv.slice(2));
	const mode = resolveMode(flags);
	const discovery = discoverCatalogFromDocsRoot();
	const manifest = buildCatalogManifest();
	const dbLabel = supabaseProjectLabel(process.env.PUBLIC_SUPABASE_URL);

	if (flags.json) {
		const base = { mode, discovery, manifest };
		if (mode === 'local') {
			console.log(JSON.stringify(base, null, 2));
			return;
		}
		const admin = createSupabaseAdminClient();
		const plan = await planCatalogSync(admin, discovery);
		if (mode === 'dry-run' || mode === 'report') {
			console.log(JSON.stringify({ ...base, plan }, null, 2));
			return;
		}
		const conflicts = plan.operations.some((o) => o.opType === 'conflict' || o.opType === 'invalid');
		assertCatalogApplyAllowed({
			apply: true,
			planBlocking: plan.blockingCount > 0,
			hasConflicts: conflicts,
			incompleteDatabaseRead: plan.incompleteDatabaseRead,
		});
		const sync = await syncCatalogToDatabase(admin, discovery, {
			apply: true,
			allowArchive: flags.allowArchive,
			plan,
		});
		console.log(JSON.stringify({ ...base, plan, sync }, null, 2));
		if (sync.errors.length) process.exitCode = 1;
		return;
	}

	if (mode === 'local') {
		if (discovery.issues.length) {
			console.log('\nValidation:');
			for (const issue of discovery.issues) {
				console.log(`  [${issue.severity}] ${issue.code}: ${issue.message}`);
			}
		}
		printHumanReport({ mode, dbLabel, discovery, manifest });
		if (discovery.issues.some((i) => i.severity === 'error')) process.exitCode = 1;
		return;
	}

	const admin = createSupabaseAdminClient();
	const plan = await planCatalogSync(admin, discovery);

	let deploymentConfirmation: string | null = deploymentConfirmationFromEnv();
	if (flags.verifyDeployment && deploymentConfirmation) {
		const createPaths = plan.operations
			.filter((o) => o.opType === 'create_lesson' && o.lessonId)
			.map((o) => discovery.lessons.find((l) => l.id === o.lessonId)?.path ?? '')
			.filter(Boolean);
		if (createPaths.length) {
			const verify = await verifyDeployedLessonRoutes({
				baseUrl: deploymentConfirmation,
				lessonPaths: createPaths,
			});
			deploymentConfirmation = verify.confirmationToken;
			if (verify.failures.length) {
				console.error('Deployment verification failed for lesson routes:', verify.failures);
				process.exitCode = 1;
				return;
			}
		}
	}

	const catalogSnapshot = buildCatalogPlanSnapshot({
		plan,
		manifest,
		supabaseUrl: process.env.PUBLIC_SUPABASE_URL,
		allowArchive: flags.allowArchive,
		deploymentConfirmation,
	});
	if (flags.savePlan) {
		assertSafePlanPath(flags.savePlan, repoRoot);
		saveApprovedCatalogPlan(flags.savePlan, {
			...catalogSnapshot,
			archiveLessonIds: flags.archiveLessonIds.length
				? [...flags.archiveLessonIds].sort()
				: catalogSnapshot.archiveLessonIds,
		});
		console.log(`Catalogue plan saved: ${flags.savePlan}`);
	}

	if (mode === 'report' || mode === 'dry-run') {
		printHumanReport({ mode, dbLabel, discovery, manifest, plan });
		if (plan.blockingCount || discovery.issues.some((i) => i.severity === 'error')) {
			process.exitCode = 1;
		}
		return;
	}

	const conflicts = plan.operations.some((o) => o.opType === 'conflict' || o.opType === 'invalid');
	try {
		assertCatalogApplyAllowed({
			apply: true,
			planBlocking: plan.blockingCount > 0,
			hasConflicts: conflicts,
			incompleteDatabaseRead: plan.incompleteDatabaseRead,
		});
		if (!flags.approvedPlan) {
			throw new CatalogPlanApprovalError(
				'Catalogue apply requires --approved-plan from --dry-run --save-plan',
			);
		}
		assertSafePlanPath(flags.approvedPlan, repoRoot);
		verifyApprovedCatalogPlan(flags.approvedPlan, catalogSnapshot);
		if (flags.allowArchive && flags.archiveLessonIds.length === 0) {
			throw new CatalogPlanApprovalError(
				'Archiving requires explicit --archive-lesson <id> for each lesson (not a broad flag alone)',
			);
		}
	} catch (err) {
		if (err instanceof CatalogApplyError || err instanceof CatalogPlanApprovalError) {
			console.error(err.message);
			process.exitCode = 1;
			return;
		}
		throw err;
	}

	console.log(`Applying catalogue updates to ${dbLabel}`);
	const sync = await syncCatalogToDatabase(admin, discovery, {
		apply: true,
		allowArchive: flags.allowArchive && flags.archiveLessonIds.length > 0,
		archiveLessonIds: flags.archiveLessonIds,
		plan,
	});
	printHumanReport({ mode, dbLabel, discovery, manifest, plan, sync });
	if (sync.errors.length) {
		console.error('\nErrors:');
		for (const e of sync.errors) console.error(`  - ${e}`);
		process.exitCode = 1;
	}
}

main().catch((err) => {
	console.error(err);
	process.exit(1);
});