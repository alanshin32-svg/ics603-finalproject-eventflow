import os
from collections.abc import Iterator
from datetime import date, time, timedelta
from uuid import uuid4

import psycopg
import pytest
from dotenv import load_dotenv

from db.queries import find_same_day_events


@pytest.fixture
def conn() -> Iterator[psycopg.Connection]:
    load_dotenv()
    with (
        psycopg.connect(os.environ["DATABASE_URL"]) as connection,
        connection.transaction(force_rollback=True),
    ):
        yield connection


def test_room_schedule_filters_and_orders_events(conn: psycopg.Connection) -> None:
    key = "ROOM" + uuid4().hex.upper()
    day = date(2026, 10, 22)
    kind = conn.execute("INSERT INTO kinds (name) VALUES (%s) RETURNING id", (key,)).fetchone()
    assert kind is not None
    for title, on, room, start, end in [
        ("Study session", day, key, time(18), None),
        ("Other room", day, key + "B", time(17), None),
        ("Other day", day + timedelta(days=1), key, time(17), None),
        ("Resume review", day, key, time(17), time(19)),
    ]:
        announcement = conn.execute(
            "INSERT INTO announcements (original_text, posted_date) VALUES (%s, %s) RETURNING id",
            (title, day),
        ).fetchone()
        assert announcement is not None
        conn.execute(
            """INSERT INTO events (announcement_id, kind_id, title, description,
                   event_date, location, location_key, start_time, end_time)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (announcement[0], kind[0], title, title, on, room.lower(), room, start, end),
        )

    assert find_same_day_events(conn, day, key) == [
        ("Resume review", time(17), time(19)),
        ("Study session", time(18), None),
    ]
    assert find_same_day_events(conn, day, key + "C") == []
