-- migrate:up

-- One original announcement submitted for an approved event.
CREATE TABLE announcements (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    original_text text NOT NULL CHECK (original_text ~ '[^[:space:]]'),
    posted_date date NOT NULL,
    entered_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- One event classification available on the ACM form.
CREATE TABLE kinds (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL CHECK (name ~ '[^[:space:]]')
);

CREATE UNIQUE INDEX kinds_name_idx ON kinds (lower(name));

-- One special interest group available on the ACM form.
CREATE TABLE sigs (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL CHECK (name ~ '[^[:space:]]')
);

CREATE UNIQUE INDEX sigs_name_idx ON sigs (lower(name));

-- One recognized room and its Python-generated comparison key.
CREATE TABLE rooms (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL UNIQUE CHECK (name ~ '[^[:space:]]'),
    normalized_key text NOT NULL UNIQUE CHECK (normalized_key ~ '[^[:space:]]')
);

-- One approved event scheduled on a single Hawaii calendar day.
CREATE TABLE events (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    announcement_id integer NOT NULL UNIQUE REFERENCES announcements (id) ON DELETE RESTRICT,
    title text NOT NULL CHECK (title ~ '[^[:space:]]'),
    description text NOT NULL CHECK (description ~ '[^[:space:]]'),
    event_date date NOT NULL,
    start_time time NOT NULL CHECK (start_time < TIME '24:00'),
    end_time time CHECK (end_time > start_time AND end_time < TIME '24:00'),
    location text CHECK (location ~ '[^[:space:]]'),
    location_key text CHECK (location_key ~ '[^[:space:]]'),
    room_id integer REFERENCES rooms (id) ON DELETE RESTRICT,
    kind_id integer NOT NULL REFERENCES kinds (id) ON DELETE RESTRICT,
    sig_id integer REFERENCES sigs (id) ON DELETE RESTRICT,
    approved_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK ((location IS NULL) = (location_key IS NULL)),
    CHECK (room_id IS NULL OR location IS NOT NULL)
);

CREATE INDEX events_room_id_idx ON events (room_id);
CREATE INDEX events_kind_id_idx ON events (kind_id);
CREATE INDEX events_sig_id_idx ON events (sig_id);
CREATE INDEX events_schedule_idx ON events (event_date, location_key);

-- One officer's final decision on a single field of an approved event.
CREATE TABLE review_decisions (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    event_id integer NOT NULL REFERENCES events (id) ON DELETE CASCADE,
    field_name text NOT NULL CHECK (field_name IN (
        'title', 'description', 'event_date', 'start_time',
        'end_time', 'location', 'kind', 'sig'
    )),
    original_value text,
    source_quote text,
    decision text NOT NULL CHECK (decision IN ('approved', 'edited', 'rejected')),
    reviewed_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (event_id, field_name)
);

-- migrate:down
