#!/usr/bin/env npx tsx
/**
 * Sync courses/lessons from src/content/docs into Supabase.
 * Requires PUBLIC_SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY in environment or .env (loaded via dotenv if present).
 */
import { readFileSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { discoverCatalogFromDocsRoot } from '../src/lib/learning/discover-catalog';
import { syncCatalogToDatabase } from '../src/lib/learning/sync-catalog';
import { createSupabaseAdminClient } from '../src/lib/supabase/admin';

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

async function main() {
	const discovery = discoverCatalogFromDocsRoot();
	console.log(`Discovered ${discovery.lessons.length} trackable lessons.`);
	if (discovery.issues.length) {
		console.log('\nValidation:');
		for (const issue of discovery.issues) {
			console.log(`  [${issue.severity}] ${issue.code}: ${issue.message}`);
		}
	}

	const admin = createSupabaseAdminClient();
	const report = await syncCatalogToDatabase(admin, discovery);

	console.log('\nSync report:');
	console.log(`  Courses upserted: ${report.coursesUpserted}`);
	console.log(`  Lessons added: ${report.lessonsAdded}`);
	console.log(`  Lessons updated: ${report.lessonsUpdated}`);
	console.log(`  Lessons archived: ${report.lessonsArchived}`);
	console.log(`  Lessons unchanged: ${report.lessonsUnchanged}`);
	if (report.errors.length) {
		console.error('\nErrors:');
		for (const err of report.errors) console.error(`  - ${err}`);
		process.exitCode = 1;
	}
}

main().catch((err) => {
	console.error(err);
	process.exit(1);
});