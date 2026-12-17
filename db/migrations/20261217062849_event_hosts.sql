-- migrate:up

-- One SIG hosting one event, with each pair allowed only once.
CREATE TABLE event_sigs (
    event_id integer NOT NULL REFERENCES events (id) ON DELETE CASCADE,
    sig_id integer NOT NULL REFERENCES sigs (id) ON DELETE RESTRICT,
    PRIMARY KEY (event_id, sig_id)
);
CREATE INDEX event_sigs_sig_id_idx ON event_sigs (sig_id);

-- Preserve existing assignments before retiring the single-SIG column and its index.
INSERT INTO event_sigs (event_id, sig_id)
SELECT id, sig_id FROM events WHERE sig_id IS NOT NULL;
ALTER TABLE events DROP COLUMN sig_id;

-- One outside host as listed for an event, in officer-approved display order.
CREATE TABLE outside_hosts (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    event_id integer NOT NULL REFERENCES events (id) ON DELETE CASCADE,
    name text NOT NULL CHECK (name ~ '[^[:space:]]'),
    url text CHECK (url ~ '[^[:space:]]'),
    sort_order integer NOT NULL,
    UNIQUE (event_id, sort_order)
);

ALTER TABLE review_decisions DROP CONSTRAINT review_decisions_field_name_check;
UPDATE review_decisions SET field_name = 'sigs' WHERE field_name = 'sig';
ALTER TABLE review_decisions ADD CONSTRAINT review_decisions_field_name_check
    CHECK (field_name IN (
        'title', 'description', 'event_date', 'start_time', 'end_time',
        'location', 'kind', 'sigs', 'outside_hosts'
    ));

-- migrate:down
