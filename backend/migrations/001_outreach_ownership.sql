alter table public.outreaches
  add column if not exists user_id uuid references auth.users(id) on delete cascade;

create index if not exists outreaches_user_id_created_at_idx
  on public.outreaches (user_id, created_at desc);

alter table public.outreaches enable row level security;

drop policy if exists "Users can manage their own outreaches" on public.outreaches;
create policy "Users can manage their own outreaches"
  on public.outreaches
  for all
  to authenticated
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);
