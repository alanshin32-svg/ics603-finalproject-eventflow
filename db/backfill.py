"""Run with python -m db.backfill using the maintenance database login."""

import os

import psycopg
from dotenv import load_dotenv

from app import embeddings


def backfill(conn: psycopg.Connection) -> int:
    """Fill only missing embeddings and stop on the first unavailable response."""
    rows = conn.execute(
        """SELECT e.id, e.title, k.name, e.description, a.original_text
           FROM events e JOIN kinds k ON e.kind_id=k.id
           JOIN announcements a ON e.announcement_id=a.id
           WHERE e.embedding IS NULL ORDER BY e.id"""
    ).fetchall()
    count = 0
    for event_id, title, kind, description, announcement in rows:
        vector = embeddings.embed(
            embeddings.event_text(title, kind, description, announcement)
        )
        if vector is None:
            raise RuntimeError("Embedding service unavailable. Retry later.")
        count += conn.execute(
            "UPDATE events SET embedding=%s::vector WHERE id=%s AND embedding IS NULL",
            (vector, event_id),
        ).rowcount
    return count


if __name__ == "__main__":
    load_dotenv()
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as connection:
        print("Events indexed:", backfill(connection))
