-- Phase 3: courses, lessons catalogue, lesson_progress (apply after profiles migration)

-- ---------------------------------------------------------------------------
-- courses
-- ---------------------------------------------------------------------------
create table if not exists public.courses (
  id uuid primary key default gen_random_uuid(),
  slug text not null unique,
  title text not null,
  description text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint courses_slug_format check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$')
);

comment on table public.courses is 'Published course catalogue; synced from site content metadata.';

-- ---------------------------------------------------------------------------
-- lessons
-- ---------------------------------------------------------------------------
create table if not exists public.lessons (
  id text primary key,
  course_id uuid not null references public.courses (id) on delete restrict,
  slug text not null,
  title text not null,
  path text not null unique,
  sort_order integer not null default 0,
  status text not null default 'active' check (status in ('active', 'archived')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

comment on table public.lessons is 'Trackable lessons; id is stable Starlight content slug (immutable for progress).';
comment on column public.lessons.status is 'archived = removed from site catalogue; progress rows are retained.';

create index if not exists lessons_course_id_sort_idx on public.lessons (course_id, sort_order);
create index if not exists lessons_status_idx on public.lessons (status);

-- ---------------------------------------------------------------------------
-- lesson_progress
-- ---------------------------------------------------------------------------
create table if not exists public.lesson_progress (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  lesson_id text not null references public.lessons (id) on delete restrict,
  first_accessed_at timestamptz not null default now(),
  last_accessed_at timestamptz not null default now(),
  completed boolean not null default false,
  completed_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint lesson_progress_user_lesson_unique unique (user_id, lesson_id),
  constraint lesson_progress_completed_at_consistency check (
    (completed = false and completed_at is null)
    or (completed = true and completed_at is not null)
  )
);

create index if not exists lesson_progress_user_id_idx on public.lesson_progress (user_id);
create index if not exists lesson_progress_user_last_accessed_idx on public.lesson_progress (user_id, last_accessed_at desc);
create index if not exists lesson_progress_lesson_id_idx on public.lesson_progress (lesson_id);

-- ---------------------------------------------------------------------------
-- updated_at triggers (shared pattern)
-- ---------------------------------------------------------------------------
create or replace function public.set_row_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at := now();
  return new;
end;
$$;

drop trigger if exists courses_set_updated_at on public.courses;
create trigger courses_set_updated_at
  before update on public.courses
  for each row
  execute function public.set_row_updated_at();

drop trigger if exists lessons_set_updated_at on public.lessons;
create trigger lessons_set_updated_at
  before update on public.lessons
  for each row
  execute function public.set_row_updated_at();

drop trigger if exists lesson_progress_set_updated_at on public.lesson_progress;
create trigger lesson_progress_set_updated_at
  before update on public.lesson_progress
  for each row
  execute function public.set_row_updated_at();

-- ---------------------------------------------------------------------------
-- Row Level Security
-- ---------------------------------------------------------------------------
alter table public.courses enable row level security;
alter table public.lessons enable row level security;
alter table public.lesson_progress enable row level security;

drop policy if exists "Courses: public read" on public.courses;
create policy "Courses: public read"
  on public.courses
  for select
  to anon, authenticated
  using (true);

drop policy if exists "Lessons: anon read active" on public.lessons;
create policy "Lessons: anon read active"
  on public.lessons
  for select
  to anon
  using (status = 'active');

drop policy if exists "Lessons: authenticated read" on public.lessons;
create policy "Lessons: authenticated read"
  on public.lessons
  for select
  to authenticated
  using (true);

drop policy if exists "Lesson progress: select own" on public.lesson_progress;
create policy "Lesson progress: select own"
  on public.lesson_progress
  for select
  to authenticated
  using (auth.uid() = user_id);

drop policy if exists "Lesson progress: insert own" on public.lesson_progress;
create policy "Lesson progress: insert own"
  on public.lesson_progress
  for insert
  to authenticated
  with check (auth.uid() = user_id);

drop policy if exists "Lesson progress: update own" on public.lesson_progress;
create policy "Lesson progress: update own"
  on public.lesson_progress
  for update
  to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

-- No DELETE policy: learners cannot remove progress via client API.