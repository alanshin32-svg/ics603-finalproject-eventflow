import os
from datetime import date, timedelta
from uuid import uuid4

import psycopg
from dotenv import load_dotenv
from fastapi.testclient import TestClient

from app import main
from app.review import normalized


def test_campus_venues() -> None:
    assert normalized("CC Ballroom") == normalized("Campus Center Ballroom")
    assert normalized("Campus Center Dining Room") == normalized("Campus Center Executive Dining Room")
    assert normalized("Information Technology Center, Room 105AB") == "ITC105AB"
    assert normalized("ITC 105A") != normalized("ITC 105AB")
    assert normalized("Off-campus cafe") == "OFFCAMPUSCAFE"


def test_icspace_room_aliases() -> None:
    for name in ("ICSpace (POST 318B)", "post318b", "POST 318B", "ICSpace"):
        assert normalized(name) == "POST318B"
    assert normalized("POST 318") == "POST318"
    assert normalized("POST 318C") == "POST318C"


def test_future_date_boundary() -> None:
    from app.review import date_warnings

    today = date(2027, 3, 1)
    assert not date_warnings(date(2028, 3, 1), today)
    assert date_warnings(date(2028, 3, 2), today)
    assert not date_warnings(date(2029, 2, 28), date(2028, 2, 29))
    assert date_warnings(date(2029, 3, 1), date(2028, 2, 29))


def test_review_save_reopen_and_conflict(monkeypatch) -> None:
    seen = []

    def fake_embed(text: str) -> list[float] | None:
        seen.append(text)
        if text == "offline":
            return None
        return (
            [1.0, 0.0] + [0.0] * 1534
            if "Git workshop" in text or text == "learn version control"
            else [0.0, 1.0] + [0.0] * 1534
        )

    monkeypatch.setattr("app.embeddings.embed", fake_embed)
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
                rooms = client.get("/api/options").json()["rooms"]
                assert {"ICSPACEPOST318B", "POST318B", "ICSPACE"} <= set(rooms)
                assert {"CAMPUSCENTERBALLROOM", "CCBALLROOM", "ITC105AB", "CAMPUSCENTERDININGROOM"} <= set(rooms)
                assert "OFFCAMPUSCAFE" not in rooms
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
                assert "Git workshop" in seen[0] and "Git with Lab" in seen[0]
                data["reviewed"].update(
                    title="Study session",
                    location="POST" + key,
                    time="18:00",
                    end_time="",
                )
                warning = client.post("/api/events", json=data)
                assert warning.status_code == 409
                assert "17:00" in warning.text and "Potential" in warning.text
                data["reviewed"]["end_time"] = "18:30"
                overlap = client.post("/api/events", json=data)
                assert "Confirmed overlap" in overlap.text
                data["warnings"] = overlap.json()["detail"]
                assert client.post("/api/events", json=data).status_code == 201
                monkeypatch.setattr("app.embeddings.embed", lambda text: None)
                data["reviewed"].update(title="Offline", location="")
                offline = client.post("/api/events", json=data)
                assert offline.status_code == 201
                data["reviewed"].update(date="5555-03-05", title="Future event")
                warning = client.post("/api/events", json=data)
                assert warning.status_code == 409
                assert "5555-03-05" in warning.text
                data["warnings"] = warning.json()["detail"]
                data["reviewed"]["date"] = "5555-03-06"
                assert client.post("/api/events", json=data).status_code == 409
                data["reviewed"]["date"] = "5555-03-05"
                assert client.post("/api/events", json=data).status_code == 201
                data["reviewed"].update(location="ICSpace (POST 318B)", title=key)
                saved_room = client.post("/api/events", json=data)
                assert saved_room.status_code == 201
                room = conn.execute(
                    """SELECT e.location, e.location_key, r.normalized_key
                       FROM events e JOIN rooms r ON r.id = e.room_id WHERE e.id = %s""",
                    (saved_room.json()["id"],),
                ).fetchone()
                assert room == ("ICSpace (POST 318B)", "POST318B", "POST318B")
                data["reviewed"]["location"] = "POST318B"
                same = client.post("/api/events", json=data)
                assert same.status_code == 409 and key in same.text
                data["reviewed"]["location"] = "POST 318"
                assert client.post("/api/events", json=data).status_code == 201
                monkeypatch.setattr("app.embeddings.embed", fake_embed)
            with TestClient(app) as reopened:
                result = reopened.get(f"/api/events/{event_id}").json()
                assert result["title"] == "Git workshop"
                assert "embedding" not in result
                ranked = reopened.post(
                    "/api/search", json={"query": "learn version control"}
                )
                assert ranked.status_code == 200
                assert ranked.json()[0]["id"] == event_id
                assert "embedding" not in ranked.json()[0]
                assert offline.json()["id"] not in [e["id"] for e in ranked.json()]
                assert (
                    reopened.get(f"/api/events/{offline.json()['id']}").json()["title"]
                    == "Offline"
                )
                assert (
                    reopened.post("/api/search", json={"query": "  "}).status_code
                    == 422
                )
                assert (
                    reopened.post("/api/search", json={"query": "offline"}).status_code
                    == 503
                )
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
