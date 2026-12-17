-- migrate:up

INSERT INTO rooms (name, normalized_key) VALUES ('POST 318B', 'POST318B');

-- migrate:down

-- The room foreign key prevents removing a room used by saved events.
DELETE FROM rooms WHERE normalized_key = 'POST318B' AND name = 'POST 318B';
