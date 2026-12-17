-- migrate:up

ALTER TABLE events
    ADD COLUMN rsvp_link text CHECK (rsvp_link ~* '^https?://[^[:space:]]+$'),
    ADD COLUMN show_acm_as_host boolean NOT NULL DEFAULT false;

ALTER TABLE review_decisions DROP CONSTRAINT review_decisions_field_name_check;
ALTER TABLE review_decisions ADD CONSTRAINT review_decisions_field_name_check
    CHECK (field_name IN (
        'title', 'description', 'event_date', 'start_time', 'end_time',
        'location', 'kind', 'sigs', 'outside_hosts', 'rsvp_link', 'show_acm_as_host'
    ));

-- migrate:down
