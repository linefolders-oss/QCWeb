export type Json = string | number | boolean | null | { [key: string]: Json | undefined } | Json[];

export type LessonStatus = 'active' | 'archived';

export type Database = {
	public: {
		Tables: {
			profiles: {
				Row: {
					id: string;
					display_name: string | null;
					avatar_url: string | null;
					created_at: string;
					updated_at: string;
				};
				Insert: {
					id: string;
					display_name?: string | null;
					avatar_url?: string | null;
					created_at?: string;
					updated_at?: string;
				};
				Update: {
					display_name?: string | null;
					avatar_url?: string | null;
					updated_at?: string;
				};
				Relationships: [];
			};
			courses: {
				Row: {
					id: string;
					slug: string;
					title: string;
					description: string;
					created_at: string;
					updated_at: string;
				};
				Insert: {
					id?: string;
					slug: string;
					title: string;
					description: string;
					created_at?: string;
					updated_at?: string;
				};
				Update: {
					slug?: string;
					title?: string;
					description?: string;
					updated_at?: string;
				};
				Relationships: [];
			};
			lessons: {
				Row: {
					id: string;
					course_id: string;
					slug: string;
					title: string;
					path: string;
					sort_order: number;
					status: LessonStatus;
					created_at: string;
					updated_at: string;
				};
				Insert: {
					id: string;
					course_id: string;
					slug: string;
					title: string;
					path: string;
					sort_order?: number;
					status?: LessonStatus;
					created_at?: string;
					updated_at?: string;
				};
				Update: {
					course_id?: string;
					slug?: string;
					title?: string;
					path?: string;
					sort_order?: number;
					status?: LessonStatus;
					updated_at?: string;
				};
				Relationships: [
					{
						foreignKeyName: 'lessons_course_id_fkey';
						columns: ['course_id'];
						referencedRelation: 'courses';
						referencedColumns: ['id'];
					},
				];
			};
			lesson_progress: {
				Row: {
					id: string;
					user_id: string;
					lesson_id: string;
					first_accessed_at: string;
					last_accessed_at: string;
					completed: boolean;
					completed_at: string | null;
					created_at: string;
					updated_at: string;
				};
				Insert: {
					id?: string;
					user_id: string;
					lesson_id: string;
					first_accessed_at?: string;
					last_accessed_at?: string;
					completed?: boolean;
					completed_at?: string | null;
					created_at?: string;
					updated_at?: string;
				};
				Update: {
					last_accessed_at?: string;
					completed?: boolean;
					completed_at?: string | null;
					updated_at?: string;
				};
				Relationships: [
					{
						foreignKeyName: 'lesson_progress_lesson_id_fkey';
						columns: ['lesson_id'];
						referencedColumns: ['id'];
						referencedRelation: 'lessons';
					},
				];
			};
		};
		Views: Record<string, never>;
		Functions: Record<string, never>;
		Enums: Record<string, never>;
	};
};

export type Profile = Database['public']['Tables']['profiles']['Row'];
export type CourseRow = Database['public']['Tables']['courses']['Row'];
export type LessonRow = Database['public']['Tables']['lessons']['Row'];
export type LessonProgressRow = Database['public']['Tables']['lesson_progress']['Row'];