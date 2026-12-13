import { describe, expect, it } from 'vitest';
import { createServer } from 'node:http';
import {
	authResponsesIndistinguishable,
	verifyDeployedLessonRoutes,
} from '../src/lib/learning/catalog-deployment';

describe('deployment verification', () => {
	it('detects indistinguishable auth middleware', () => {
		const a = { status: 401, bodySnippet: '<html>login required</html>' };
	 expect(authResponsesIndistinguishable(a, { ...a })).toBe(true);
		expect(authResponsesIndistinguishable(a, { status: 403, bodySnippet: a.bodySnippet })).toBe(false);
	});

	it('accepts public lesson route and rejects missing route', async () => {
		const server = createServer((req, res) => {
			if (req.url?.includes('missing-probe')) {
				res.writeHead(404);
				res.end();
			} else if (req.url?.includes('introduction-to-linear-algebra')) {
				res.writeHead(200, { 'content-type': 'text/html' });
				res.end('<html><body>01 introduction linear algebra</body></html>');
			} else {
				res.writeHead(404);
				res.end();
			}
		});
		await new Promise<void>((resolve) => server.listen(0, resolve));
		const port = (server.address() as { port: number }).port;
		const base = `http://127.0.0.1:${port}`;
		const result = await verifyDeployedLessonRoutes({
			baseUrl: base,
			lessonPaths: ['/quantum-mechanics/module-01-pre-course/01-introduction-to-linear-algebra/'],
			missingProbePath: '/missing-probe/',
			expectedBodyHints: ['introduction'],
		});
		expect(result.ok).toBe(1);
		expect(result.failures).toHaveLength(0);
		server.close();
	});

	it('rejects generic auth for both known and missing paths', async () => {
		const body = '<html>Unauthorized</html>';
		const server = createServer((req, res) => {
			res.writeHead(401, { 'content-type': 'text/html' });
			res.end(body);
		});
		await new Promise<void>((resolve) => server.listen(0, resolve));
		const port = (server.address() as { port: number }).port;
		const base = `http://127.0.0.1:${port}`;
		const result = await verifyDeployedLessonRoutes({
			baseUrl: base,
			lessonPaths: ['/lesson/'],
			missingProbePath: '/missing/',
		});
		expect(result.ok).toBe(0);
		expect(result.failures[0]?.reason).toBe('auth_middleware_indistinguishable_from_missing_route');
		server.close();
	});
});