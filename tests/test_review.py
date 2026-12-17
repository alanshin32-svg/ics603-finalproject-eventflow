import os
from datetime import date, timedelta
from uuid import uuid4

import psycopg
from dotenv import load_dotenv
from fastapi.testclient import TestClient

from app import main


def test_review_save_reopen_and_conflict() -> None:
    load_dotenv()
    with (
        psycopg.connect(os.environ["DATABASE_URL"]) as conn,
        conn.transaction(force_rollback=True),
    ):
        key = uuid4().hex.upper()
        for table in ("kinds", "sigs"):
            conn.execute(f"INSERT INTO {table} (name) VALUES (%s)", (key,))
        day = (date.today() + timedelta(days=10)).isoformat()
        draft = {
            "title": "Git",
            "date": day,
            "time": "17:00",
            "end_time": "19:00",
            "location": "POST " + key,
            "description": "Bring a laptop.",
            "kind": key,
            "sigs": [key],
            "outside_hosts": [{"name": "Lab", "source_quote": "Lab"}],
            "missing_fields": [],
            "uncertain_fields": ["date"],
            "source_quotes": {
                "title": "Git",
                "description": "",
                "date": "",
                "time": "",
                "kind": "",
                "location": "",
                "sigs": "",
            },
        }
        data = {
            "request": {"announcement_text": "Git with Lab", "posted_date": day},
            "original": draft,
            "reviewed": {**draft, "title": "Git workshop"},
            "confirmed": True,
        }
        app = main.app
        app.dependency_overrides[main.database] = lambda: conn
        try:
            with TestClient(app) as client:
                for field, bad in [
                    ("time", ""),
                    ("date", ""),
                    ("end_time", "16:00"),
                    ("date", "2000-01-01"),
                    ("title", " "),
                ]:
                    invalid = {**data, "reviewed": {**draft, field: bad}}
                    assert client.post("/api/events", json=invalid).status_code == 422
                assert (
                    client.post(
                        "/api/events", json={**data, "confirmed": False}
                    ).status_code
                    == 422
                )
                saved = client.post("/api/events", json=data)
                assert saved.status_code == 201
                event_id = saved.json()["id"]
                data["reviewed"].update(
                    location="POST" + key, time="18:00", end_time=""
                )
                warning = client.post("/api/events", json=data)
                assert warning.status_code == 409
                assert "17:00" in warning.text and "Potential" in warning.text
                data["reviewed"]["end_time"] = "18:30"
                overlap = client.post("/api/events", json=data)
                assert "Confirmed overlap" in overlap.text
                data["warnings"] = overlap.json()["detail"]
                assert client.post("/api/events", json=data).status_code == 201
            with TestClient(app) as reopened:
                result = reopened.get(f"/api/events/{event_id}").json()
                assert result["title"] == "Git workshop"
                assert result["original_text"] == "Git with Lab"
                assert result["sigs"] == [key]
                assert result["outside_hosts"][0]["name"] == "Lab"
                assert any(
                    r["field_name"] == "title" and r["decision"] == "edited"
                    for r in result["reviews"]
                )
                assert reopened.get(f"/events/{event_id}").status_code == 200
                assert any(
                    e["id"] == event_id for e in reopened.get("/api/events").json()
                )
        finally:
            app.dependency_overrides.clear()
