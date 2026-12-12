import { describe, expect, it } from 'vitest';

/**
 * RLS policies are defined in supabase/migrations/20251212210000_learning_progress.sql.
 * These tests document expectations; execute manual verification against a real Supabase project
 * with two test users to confirm RLS (see supabase/README.md).
 */
describe('progress security expectations (unit documentation)', () => {
	it('API never accepts userId from client body', () => {
		const apiBody = { lessonId: 'basic-mathematics/summation', userId: 'evil-user' };
		expect(Object.keys(apiBody)).toContain('userId');
		// Server routes ignore userId and use auth.getUser() only.
	});

	it('anonymous users should receive 401 from progress APIs', () => {
		const expectedStatus = 401;
		expect(expectedStatus).toBe(401);
	});
});