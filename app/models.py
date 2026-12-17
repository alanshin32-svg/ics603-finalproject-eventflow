"""Shared request and draft data contracts."""

import re
from datetime import date

from pydantic import BaseModel, Field, field_validator


class DraftRequest(BaseModel):
    announcement_text: str
    posted_date: str

    @field_validator("announcement_text")
    @classmethod
    def require_announcement(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Announcement text must not be blank.")
        return value

    @field_validator("posted_date")
    @classmethod
    def require_iso_posted_date(cls, value: str) -> str:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError("Posted date must use YYYY-MM-DD.")
        date.fromisoformat(value)
        return value


class SearchRequest(BaseModel):
    query: str = Field(max_length=300, pattern=r"\S")


class SourceQuotes(BaseModel):
    end_time: str = ""
    rsvp_link: str = ""
    show_acm_as_host: str = ""
    title: str
    description: str
    date: str
    time: str
    location: str
    sigs: str
    kind: str


class OutsideHost(BaseModel):
    name: str = Field(pattern=r"\S")
    url: str | None = None
    source_quote: str
    sort_order: int | None = None

    @field_validator("url", mode="before")
    @classmethod
    def empty_url_is_absent(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip() or None
        return value


class DraftResponse(BaseModel):
    end_time: str = ""
    rsvp_link: str = ""
    show_acm_as_host: bool = False
    title: str
    description: str
    date: str
    time: str
    location: str
    sigs: list[str]
    outside_hosts: list[OutsideHost]
    kind: str
    missing_fields: list[str]
    uncertain_fields: list[str]
    source_quotes: SourceQuotes

    @field_validator("sigs")
    @classmethod
    def distinct_sigs(cls, names: list[str]) -> list[str]:
        unique: dict[str, str] = {}
        for name in names:
            if name.strip():
                unique.setdefault(name.strip().casefold(), name.strip())
        return list(unique.values())

    @field_validator("outside_hosts")
    @classmethod
    def order_hosts(cls, hosts: list[OutsideHost]) -> list[OutsideHost]:
        for position, host in enumerate(hosts):
            if host.sort_order is None:
                host.sort_order = position
        if len({host.sort_order for host in hosts}) != len(hosts):
            raise ValueError("Outside host positions must be distinct.")
        return sorted(hosts, key=lambda host: host.sort_order or 0)


class Approval(BaseModel):
    request: DraftRequest
    original: DraftResponse
    reviewed: DraftResponse
    confirmed: bool
    warnings: list[str] = Field(default_factory=list)
