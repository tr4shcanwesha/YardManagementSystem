create table if not exists public.vehicle_entries (
  pass_id text primary key,
  vehicle_number text not null,
  carrier text not null,
  goods text not null,
  arrival_time timestamptz not null,
  exit_time timestamptz,
  status text not null,
  location text not null check (location in ('queue', 'yard', 'exited')),
  parking_slot text,
  dwell_minutes integer not null default 0 check (dwell_minutes >= 0),
  turnaround_minutes integer not null default 0 check (turnaround_minutes >= 0),
  created_at timestamptz not null default now()
);

create table if not exists public.vehicles (
  vehicle_id text primary key,
  plate_number text not null,
  vehicle_type text not null,
  carrier text not null,
  driver_id text not null
);

create table if not exists public.parking_slots (
  slot_id text primary key,
  zone text not null,
  nearest_dock text not null,
  distance_to_dock_m integer not null,
  max_vehicle_type text not null,
  status text not null,
  congestion_score double precision not null
);

create table if not exists public.vehicle_visits (
  visit_id text primary key,
  vehicle_id text not null references public.vehicles(vehicle_id),
  arrival_time timestamptz not null,
  queue_wait_min integer not null,
  loading_duration_min integer not null,
  slot_distance_to_dock_m integer not null,
  total_dwell_min integer not null,
  detention_threshold_min integer not null,
  detention_min integer not null,
  dock_id text not null,
  completed boolean not null
);

create table if not exists public.parking_rl_experiences (
  episode integer not null,
  step integer not null,
  state text not null,
  vehicle_type text not null,
  target_dock text not null,
  wait_min integer not null,
  yard_congestion double precision not null,
  action_slot_id text not null,
  action_distance_m integer not null,
  action_slot_congestion double precision not null,
  reward double precision not null,
  next_state text not null,
  done boolean not null,
  primary key (episode, step)
);

create table if not exists public.queue_rl_experiences (
  episode integer not null,
  step integer not null,
  queue_state text not null,
  queue_length integer not null,
  vehicle_id text not null,
  wait_min integer not null,
  expected_loading_min integer not null,
  urgency text not null,
  action_vehicle_id text not null,
  reward double precision not null,
  next_state text not null,
  done boolean not null,
  primary key (episode, step)
);

notify pgrst, 'reload schema';
