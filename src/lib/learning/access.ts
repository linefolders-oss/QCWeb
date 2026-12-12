/**
 * Future subscription access (not enforced in Phase 1).
 *
 * Planned frontmatter on docs (Starlight schema extension later):
 *   access: 'free' | 'premium'   // default TBD at rollout
 *   lessonId: string             // optional override; else slug from path
 *   courseId: string             // e.g. quantum-mechanics-module-03
 *
 * Server-side API routes (Astro SSR) must verify Supabase session + entitlements
 * before serving premium MDX or assets. Client-only locks are insufficient.
 */
export type LessonAccessTier = 'free' | 'premium';

export type PlannedLessonAccessMeta = {
	lessonId: string;
	access?: LessonAccessTier;
	courseId?: string;
};

export type UserRole = 'visitor' | 'free' | 'premium' | 'admin';