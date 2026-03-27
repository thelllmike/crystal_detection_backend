-- Migration: Create detections table
create table if not exists detections (
    id             uuid primary key default gen_random_uuid(),
    user_id        uuid references auth.users not null,
    class_name     text          not null,
    confidence     float         not null,
    box            jsonb         not null,
    description    jsonb,
    image_filename text,
    detected_at    timestamptz   not null default now()
);

create index if not exists idx_detections_user_id
    on detections (user_id);

create index if not exists idx_detections_detected_at
    on detections (detected_at desc);
