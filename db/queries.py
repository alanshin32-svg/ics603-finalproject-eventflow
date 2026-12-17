"""PostgreSQL lookups for reviewed events."""

from datetime import date, time

import psycopg


def find_same_day_events(
    conn: psycopg.Connection, event_date: date, location_key: str
) -> list[tuple[str, time, time | None]]:
    """Return titles and start/end times for a normalized location and date."""
    return conn.execute(
        """SELECT title, start_time, end_time
           FROM events
           WHERE event_date = %s AND location_key = %s
           ORDER BY start_time, id""",
        (event_date, location_key),
    ).fetchall()
