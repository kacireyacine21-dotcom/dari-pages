create table if not exists public.properties (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users (id) on delete cascade,
  title text not null,
  wilaya text not null,
  area text not null,
  map_query text not null,
  category text not null,
  price_label text not null,
  numeric_price numeric(14, 2) not null check (numeric_price > 0),
  owner_type text not null,
  is_owner boolean not null default true,
  rooms text not null,
  floor text not null default '',
  water24 boolean not null default false,
  features text[] not null default '{}',
  images text[] not null default '{}',
  description text not null default '',
  created_at timestamptz not null default now()
);

create index if not exists properties_created_at_idx
  on public.properties (created_at desc);
create index if not exists properties_owner_id_idx
  on public.properties (owner_id);

create table if not exists public.favorites (
  user_id uuid not null references auth.users (id) on delete cascade,
  property_id uuid not null references public.properties (id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, property_id)
);

create index if not exists favorites_property_id_idx
  on public.favorites (property_id);

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'property-images',
  'property-images',
  true,
  5242880,
  array['image/jpeg', 'image/png', 'image/webp']
)
on conflict (id) do update
set public = excluded.public,
    file_size_limit = excluded.file_size_limit,
    allowed_mime_types = excluded.allowed_mime_types;

alter table public.properties enable row level security;
alter table public.favorites enable row level security;

grant select on public.properties to anon, authenticated;
grant insert, update, delete on public.properties to authenticated;
grant select, insert, delete on public.favorites to authenticated;

drop policy if exists "Anyone can read properties" on public.properties;
create policy "Anyone can read properties"
  on public.properties for select
  using (true);

drop policy if exists "Authenticated users can create their own properties" on public.properties;
create policy "Authenticated users can create their own properties"
  on public.properties for insert to authenticated
  with check (auth.uid() = owner_id);

drop policy if exists "Owners can update their own properties" on public.properties;
create policy "Owners can update their own properties"
  on public.properties for update to authenticated
  using (auth.uid() = owner_id)
  with check (auth.uid() = owner_id);

drop policy if exists "Owners can delete their own properties" on public.properties;
create policy "Owners can delete their own properties"
  on public.properties for delete to authenticated
  using (auth.uid() = owner_id);

drop policy if exists "Users can read their own favorites" on public.favorites;
create policy "Users can read their own favorites"
  on public.favorites for select to authenticated
  using (auth.uid() = user_id);

drop policy if exists "Users can add their own favorites" on public.favorites;
create policy "Users can add their own favorites"
  on public.favorites for insert to authenticated
  with check (auth.uid() = user_id);

drop policy if exists "Users can remove their own favorites" on public.favorites;
create policy "Users can remove their own favorites"
  on public.favorites for delete to authenticated
  using (auth.uid() = user_id);

drop policy if exists "Public can read property images" on storage.objects;
create policy "Public can read property images"
  on storage.objects for select
  using (bucket_id = 'property-images');

drop policy if exists "Users can upload their own property images" on storage.objects;
create policy "Users can upload their own property images"
  on storage.objects for insert to authenticated
  with check (
    bucket_id = 'property-images'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

drop policy if exists "Users can update their own property images" on storage.objects;
create policy "Users can update their own property images"
  on storage.objects for update to authenticated
  using (
    bucket_id = 'property-images'
    and (storage.foldername(name))[1] = auth.uid()::text
  )
  with check (
    bucket_id = 'property-images'
    and (storage.foldername(name))[1] = auth.uid()::text
  );

drop policy if exists "Users can delete their own property images" on storage.objects;
create policy "Users can delete their own property images"
  on storage.objects for delete to authenticated
  using (
    bucket_id = 'property-images'
    and (storage.foldername(name))[1] = auth.uid()::text
  );
