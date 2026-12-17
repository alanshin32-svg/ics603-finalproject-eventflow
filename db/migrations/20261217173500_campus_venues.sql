-- migrate:up

INSERT INTO rooms (name, normalized_key) VALUES
    ('Campus Center Ballroom', 'CAMPUSCENTERBALLROOM'),
    ('Campus Center Executive Dining Room', 'CAMPUSCENTEREXECUTIVEDININGROOM'),
    ('ITC 105AB', 'ITC105AB');

-- migrate:down

DELETE FROM rooms WHERE normalized_key IN (
    'CAMPUSCENTERBALLROOM', 'CAMPUSCENTEREXECUTIVEDININGROOM', 'ITC105AB'
);
