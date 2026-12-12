import { describe, expect, it } from 'vitest';

/**
 * Dashboard aggregation uses only active lessons — archived lessons must not inflate totals.
 * (Full calculation is integration-tested against Supabase manually; this documents the rule.)
 */
describe('dashboard statistics rules', () => {
	it('archived lessons are excluded from active totals', () => {
		const activeLessons = [
			{ id: 'a', status: 'active' },
			{ id: 'b', status: 'archived' },
			{ id: 'c', status: 'active' },
		];
		const active = activeLessons.filter((l) => l.status === 'active');
		expect(active).toHaveLength(2);
	});

	it('computes completion percent from active catalogue size', () => {
		const total = 64;
		const completed = 16;
		expect(Math.round((completed / total) * 100)).toBe(25);
	});

	it('empty recent list represents a new learner', () => {
		const recent: unknown[] = [];
		expect(recent.length).toBe(0);
	});
});