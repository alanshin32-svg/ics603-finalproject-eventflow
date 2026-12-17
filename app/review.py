"""Validate reviewed values and classify scheduling conflicts."""

from datetime import date, datetime, time, timedelta, timezone
from urllib.parse import urlsplit

from app.models import Approval, DraftResponse

ROOM_ALIASES = {
    "ICSPACE": "POST318B",
    "ICSPACEPOST318B": "POST318B",
    "CCBALLROOM": "CAMPUSCENTERBALLROOM",
    "CAMPUSCENTERDININGROOM": "CAMPUSCENTEREXECUTIVEDININGROOM",
    "CCEXECUTIVEDININGROOM": "CAMPUSCENTEREXECUTIVEDININGROOM",
    "CCEDR": "CAMPUSCENTEREXECUTIVEDININGROOM",
    "CAMPUSCENTEREDR": "CAMPUSCENTEREXECUTIVEDININGROOM",
    "ITCROOM105AB": "ITC105AB",
    "INFORMATIONTECHNOLOGYCENTER105AB": "ITC105AB",
    "INFORMATIONTECHNOLOGYCENTERROOM105AB": "ITC105AB",
    "INFORMATIONTECHNOLOGYCENTERITC105AB": "ITC105AB",
}


def normalized(location: str) -> str:
    key = "".join(c for c in location.upper() if c.isalnum())
    return ROOM_ALIASES.get(key, key)


def hawaii_today() -> date:
    return datetime.now(timezone(timedelta(hours=-10))).date()


def date_warnings(day: date, today: date) -> list[str]:
    if (day.year, day.month, day.day) <= (today.year + 1, today.month, today.day):
        return []
    return [f"{day.isoformat()} is more than a year away. Check the year before saving."]


def validate_review(data: Approval) -> tuple[date, time, time | None]:
    event = data.reviewed
    if not data.confirmed:
        raise ValueError("Confirm the date, classification and source details.")
    if not all(x.strip() for x in (event.title, event.description, event.kind)):
        raise ValueError("Enter a title, description and kind.")
    if event.location.strip() and not normalized(event.location):
        raise ValueError("Enter a location with letters or numbers.")
    check_urls(event)
    try:
        day = date.fromisoformat(event.date)
        start = time.fromisoformat(event.time)
        end = time.fromisoformat(event.end_time) if event.end_time else None
    except ValueError:
        raise ValueError("Enter a valid date and time.") from None
    if day < hawaii_today():
        raise ValueError("Choose an event date that has not passed in Hawaii.")
    if start.tzinfo or (end and end.tzinfo):
        raise ValueError("Use Hawaii local times.")
    if end and end <= start:
        raise ValueError("End time must follow start time on the same day.")
    return day, start, end


def check_urls(event: DraftResponse) -> None:
    for url in [event.rsvp_link, *(host.url for host in event.outside_hosts)]:
        if url:
            parsed = urlsplit(url)
            if (
                parsed.scheme not in ("http", "https")
                or not parsed.hostname
                or any(c.isspace() for c in url)
            ):
                raise ValueError("Use complete HTTP or HTTPS links.")


def conflicts(
    schedule: list[tuple[str, time, time | None]], start: time, end: time | None
) -> list[str]:
    messages = []
    for title, other, finish in schedule:
        if (end and end <= other) or (finish and finish <= start):
            continue
        level = "Confirmed overlap" if end and finish else "Potential conflict"
        messages.append(f"{level} with {title} at {other:%H:%M}")
    return messages


def decisions(data: Approval) -> list[tuple[str, str | None, str | None, str]]:
    before, after = data.original, data.reviewed
    quotes = before.source_quotes.model_dump()
    quotes["outside_hosts"] = " · ".join(h.source_quote for h in before.outside_hosts)
    rows = []
    for field, quote in quotes.items():
        original, final = getattr(before, field), getattr(after, field)
        decision = (
            "approved" if original == final else ("edited" if final else "rejected")
        )
        field_name = {"date": "event_date", "time": "start_time"}.get(field, field)
        value = quote if isinstance(original, list) else str(original)
        rows.append((field_name, value or None, quote or None, decision))
    return rows
