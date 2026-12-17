"""Load synthetic ACM events into an empty EventFlow database."""

import os
from dataclasses import dataclass
from pathlib import Path

import psycopg
from dotenv import load_dotenv

KINDS = (
    "Workshop",
    "Social",
    "Talk",
    "Hackathon",
    "Networking",
    "Competition",
    "Meeting",
    "Other",
)
SIGS = ("SWITCH", "ICSpark", "8bit", "Grey Hats", "PANDA", "Game Dev", "Ballroom Dance")
ROOMS = {
    "POST 318": "POST318",
    "POST 302": "POST302",
    "Holmes Hall 244": "HOLMESHALL244",
}


@dataclass(frozen=True)
class Sample:
    title: str
    description: str
    day: str
    start: str
    end: str | None
    room: str | None
    kind: str
    sigs: tuple[str, ...] = ()
    hosts: tuple[tuple[str, str | None], ...] = ()

    def announcement(self) -> str:
        when = f"{self.day} at {self.start}" + (f"–{self.end}" if self.end else "")
        where = f" in {self.room}" if self.room else ""
        names = [
            *self.sigs,
            *(f"{name} {url or ''}".strip() for name, url in self.hosts),
        ]
        by = f" Hosted by {', '.join(names)}." if names else ""
        return f"{self.title}! {when}{where}. {self.description}{by}"


SAMPLES = (
    Sample(
        "Resume Review Day",
        "Bring a printed resume for feedback from 5 to 7 PM.",
        "2026-10-22",
        "17:00",
        "19:00",
        "POST 318",
        "Networking",
    ),
    Sample(
        "Study Session",
        "Bring your notes and questions for Thursday's study group.",
        "2026-10-22",
        "18:00",
        None,
        "POST 318",
        "Meeting",
        ("8bit",),
    ),
    Sample(
        "Intro to Git",
        "Practice branching and merging in a beginner's workshop.",
        "2026-11-03",
        "18:00",
        None,
        "Holmes Hall 244",
        "Workshop",
        ("8bit", "Game Dev"),
        (("Example Lab", "https://lab.example"),),
    ),
    Sample(
        "Career Panel",
        "Hear how alumni prepared for their first interviews.",
        "2026-11-10",
        "17:00",
        None,
        None,
        "Talk",
        ("SWITCH",),
        (("Example Alumni Club", None), ("Example Tech", "https://tech.example")),
    ),
)


def insert_id(conn: psycopg.Connection, query: str, values: tuple[object, ...]) -> int:
    row = conn.execute(query, values).fetchone()
    if row is None:
        raise RuntimeError("Insert did not return an ID.")
    return int(row[0])


def seed(conn: psycopg.Connection) -> None:
    if conn.execute("SELECT 1 FROM kinds LIMIT 1").fetchone():
        print("Kinds already has rows. Nothing changed.")
        return

    kinds = {
        name: insert_id(
            conn, "INSERT INTO kinds (name) VALUES (%s) RETURNING id", (name,)
        )
        for name in KINDS
    }
    sigs = {
        name: insert_id(
            conn, "INSERT INTO sigs (name) VALUES (%s) RETURNING id", (name,)
        )
        for name in SIGS
    }
    rooms = {
        name: insert_id(
            conn,
            "INSERT INTO rooms (name, normalized_key) VALUES (%s, %s) RETURNING id",
            (name, key),
        )
        for name, key in ROOMS.items()
    }
    for sample in SAMPLES:
        announcement = insert_id(
            conn,
            "INSERT INTO announcements (original_text, posted_date) "
            "VALUES (%s, %s) RETURNING id",
            (sample.announcement(), "2026-10-20"),
        )
        event = insert_id(
            conn,
            """INSERT INTO events
                (announcement_id, title, description, event_date, start_time, end_time,
                 location, location_key, room_id, kind_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
            (
                announcement,
                sample.title,
                sample.description,
                sample.day,
                sample.start,
                sample.end,
                sample.room,
                ROOMS.get(sample.room or ""),
                rooms.get(sample.room or ""),
                kinds[sample.kind],
            ),
        )
        for sig in sample.sigs:
            conn.execute(
                "INSERT INTO event_sigs (event_id, sig_id) VALUES (%s, %s)",
                (event, sigs[sig]),
            )
        for position, (name, url) in enumerate(sample.hosts):
            conn.execute(
                "INSERT INTO outside_hosts (event_id, name, url, sort_order) "
                "VALUES (%s, %s, %s, %s)",
                (event, name, url, position),
            )
        conn.execute(
            """INSERT INTO review_decisions
            (event_id, field_name, original_value, source_quote, decision)
            VALUES (%s, %s, %s, %s, %s)""",
            (event, "title", sample.title, sample.title, "approved"),
        )
    print("Sample rows loaded.")


if __name__ == "__main__":
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    with psycopg.connect(os.environ["DATABASE_URL"]) as connection:
        seed(connection)
