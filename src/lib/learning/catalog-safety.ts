/**
 * Production write guards for catalogue synchronization (mirrors content sync conventions).
 */

export const ENV_CATALOG_ALLOW_PRODUCTION_APPLY = 'QM_CATALOG_ALLOW_PRODUCTION_APPLY';

export class CatalogApplyError extends Error {
	constructor(message: string) {
		super(message);
		this.name = 'CatalogApplyError';
	}
}

/** Redacted project label for operator verification (never includes secrets). */
export function supabaseProjectLabel(url: string | undefined): string {
	if (!url) return '(no database URL configured)';
	try {
		const host = new URL(url).hostname;
		const ref = host.split('.')[0];
		return ref ? `supabase project ref: ${ref}` : host;
	} catch {
		return '(invalid database URL)';
	}
}

export function assertCatalogApplyAllowed(options: {
	apply: boolean;
	planBlocking: boolean;
	hasConflicts: boolean;
	incompleteDatabaseRead: boolean;
}): void {
	if (!options.apply) return;
	if (process.env[ENV_CATALOG_ALLOW_PRODUCTION_APPLY] !== '1') {
		throw new CatalogApplyError(
			`Catalogue apply is blocked until explicitly reviewed. Set ${ENV_CATALOG_ALLOW_PRODUCTION_APPLY}=1 after verifying the plan.`,
		);
	}
	if (options.planBlocking || options.hasConflicts || options.incompleteDatabaseRead) {
		throw new CatalogApplyError(
			'Catalogue apply blocked: resolve validation errors, conflicts, or incomplete database reads first.',
		);
	}
}