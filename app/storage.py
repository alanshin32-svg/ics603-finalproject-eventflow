"""Database access for approval and the shared event library."""

from typing import Any

import psycopg
from psycopg.rows import dict_row

from app import embeddings
from app.models import Approval
from app.review import (
    ROOM_ALIASES,
    conflicts,
    date_warnings,
    decisions,
    hawaii_today,
    normalized,
    validate_review,
)
from db.queries import find_same_day_events


class ScheduleWarning(Exception):
    def __init__(self, warnings: list[str]):
        self.warnings = warnings


def references(conn: psycopg.Connection) -> dict[str, list[str]]:
    rooms = {row[0] for row in conn.execute("SELECT normalized_key FROM rooms")}
    return {
        "kinds": [
            row[0] for row in conn.execute("SELECT name FROM kinds ORDER BY name")
        ],
        "sigs": [row[0] for row in conn.execute("SELECT name FROM sigs ORDER BY name")],
        "rooms": sorted(rooms | {alias for alias, key in ROOM_ALIASES.items() if key in rooms}),
    }


def approve(conn: psycopg.Connection, data: Approval) -> int:
    day, start, end = validate_review(data)
    e = data.reviewed
    key = normalized(e.location)
    kind = conn.execute("SELECT id FROM kinds WHERE name=%s", (e.kind,)).fetchone()
    if not kind:
        raise ValueError("Select a listed kind.")
    sigs = conn.execute("SELECT id FROM sigs WHERE name=ANY(%s)", (e.sigs,)).fetchall()
    if len(sigs) != len(e.sigs):
        raise ValueError("Select listed SIGs.")
    warnings = date_warnings(day, hawaii_today())
    if key:
        conn.execute(
            "SELECT pg_advisory_xact_lock(hashtextextended(%s,0))",
            (day.isoformat() + key,),
        )
        warnings.extend(conflicts(find_same_day_events(conn, day, key), start, end))
    if warnings and warnings != data.warnings:
        raise ScheduleWarning(warnings)
    vector = embeddings.embed(
        embeddings.event_text(
            e.title.strip(),
            e.kind,
            e.description.strip(),
            data.request.announcement_text,
        )
    )
    announcement = conn.execute(
        "INSERT INTO announcements(original_text,posted_date) VALUES (%s,%s) RETURNING id",
        (data.request.announcement_text, data.request.posted_date),
    ).fetchone()
    assert announcement
    event = conn.execute(
        """
        INSERT INTO events(announcement_id,title,description,event_date,start_time,end_time,
            location,location_key,room_id,kind_id,rsvp_link,show_acm_as_host,embedding)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,(SELECT id FROM rooms WHERE normalized_key=%s),%s,%s,%s,%s::vector)
        RETURNING id""",
        (
            announcement[0],
            e.title.strip(),
            e.description.strip(),
            day,
            start,
            end,
            e.location.strip() or None,
            key or None,
            key,
            kind[0],
            e.rsvp_link or None,
            e.show_acm_as_host,
            vector,
        ),
    ).fetchone()
    assert event
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO event_sigs(event_id,sig_id) VALUES (%s,%s)",
            [(event[0], row[0]) for row in sigs],
        )
        cur.executemany(
            "INSERT INTO outside_hosts(event_id,name,url,sort_order) VALUES (%s,%s,%s,%s)",
            [(event[0], h.name, h.url, h.sort_order) for h in e.outside_hosts],
        )
        cur.executemany(
            """INSERT INTO review_decisions(event_id,field_name,original_value,source_quote,decision)
                         VALUES (%s,%s,%s,%s,%s)""",
            [(event[0], *row) for row in decisions(data)],
        )
    return int(event[0])


def library(conn: psycopg.Connection) -> list[dict[str, Any]]:
    with conn.cursor(row_factory=dict_row) as cur:
        return cur.execute("""SELECT e.id,title,event_date,start_time,location,k.name AS kind
            FROM events e JOIN kinds k ON k.id=e.kind_id ORDER BY approved_at DESC,e.id DESC""").fetchall()


def nearest_events(
    conn: psycopg.Connection, vector: list[float]
) -> list[dict[str, Any]]:
    """Rank up to five saved events by cosine distance, newest first for ties."""
    with conn.cursor(row_factory=dict_row) as cur:
        return cur.execute(
            """SELECT e.id,title,event_date,start_time,location,k.name AS kind,description
               FROM events e JOIN kinds k ON k.id=e.kind_id
               WHERE embedding IS NOT NULL
               ORDER BY embedding <=> %s::vector, approved_at DESC, e.id DESC LIMIT 5""",
            (vector,),
        ).fetchall()


def detail(conn: psycopg.Connection, event_id: int) -> dict[str, Any] | None:
    with conn.cursor(row_factory=dict_row) as cur:
        params = (event_id,)
        event = cur.execute(
            """SELECT e.id,e.announcement_id,e.title,e.description,e.event_date,e.start_time,
                      e.end_time,e.location,e.location_key,e.room_id,e.kind_id,e.approved_at,
                      e.rsvp_link,e.show_acm_as_host,a.original_text,a.posted_date,k.name AS kind FROM events e
            JOIN announcements a ON e.announcement_id=a.id JOIN kinds k ON k.id=e.kind_id
            WHERE e.id=%s""",
            params,
        ).fetchone()
        if event is None:
            return None
        event["sigs"] = [
            r["name"]
            for r in cur.execute(
                """SELECT name FROM sigs
            JOIN event_sigs ON sig_id=sigs.id WHERE event_id=%s ORDER BY name""",
                params,
            )
        ]
        event["outside_hosts"] = cur.execute(
            """SELECT name,url,sort_order FROM outside_hosts
            WHERE event_id=%s ORDER BY sort_order""",
            params,
        ).fetchall()
        event["reviews"] = cur.execute(
            """SELECT field_name,original_value,source_quote,decision
            FROM review_decisions WHERE event_id=%s ORDER BY id""",
            params,
        ).fetchall()
        return event
