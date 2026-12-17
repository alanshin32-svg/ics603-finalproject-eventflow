import os
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any

import psycopg
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from app import embeddings, storage
from app.agent import ConfigurationError, ExtractionError, extract_draft
from app.drafting import Extractor, draft_event
from app.models import Approval, DraftRequest, DraftResponse, SearchRequest
from app.tracing import configure_tracing


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    configure_tracing()
    yield


app = FastAPI(title="EventFlow", lifespan=lifespan)


def get_extractor() -> Extractor:
    return extract_draft


def database() -> Iterator[psycopg.Connection]:
    load_dotenv()
    try:
        with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=8) as conn:
            yield conn
    except (KeyError, psycopg.Error):
        raise HTTPException(
            503, "Event storage is unavailable. Please retry."
        ) from None


DB = Annotated[psycopg.Connection, Depends(database, scope="function")]


@app.get("/api/options")
def options(conn: DB) -> dict[str, list[str]]:
    return storage.references(conn)


@app.get("/api/events")
def events(conn: DB) -> list[dict[str, Any]]:
    return storage.library(conn)


@app.post("/api/search")
def search(request: SearchRequest, conn: DB) -> list[dict[str, Any]]:
    vector = embeddings.embed(request.query.strip())
    if vector is None:
        raise HTTPException(503, "Semantic search unavailable. Try the keyword filter.")
    return storage.nearest_events(conn, vector)


@app.get("/api/events/{event_id}")
def saved_event(event_id: int, conn: DB) -> dict[str, Any]:
    result = storage.detail(conn, event_id)
    if result is None:
        raise HTTPException(404, "Event not found.")
    return result


@app.post("/api/events", status_code=201)
def save_event(data: Approval, conn: DB) -> dict[str, int]:
    try:
        return {"id": storage.approve(conn, data)}
    except storage.ScheduleWarning as exc:
        raise HTTPException(409, exc.warnings) from None
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@app.get("/events/{event_id}", response_class=HTMLResponse)
@app.get("/events", response_class=HTMLResponse)
@app.get("/", response_class=HTMLResponse)
def read_root() -> str:
    return Path(__file__).with_name("page.html").read_text(encoding="utf-8")


@app.post("/draft", response_model=DraftResponse)
async def create_draft(
    request: DraftRequest, extractor: Annotated[Extractor, Depends(get_extractor)]
) -> DraftResponse:
    try:
        return await draft_event(request, extractor=extractor)
    except ConfigurationError:
        raise HTTPException(
            status_code=503, detail="Event extraction is not configured."
        ) from None
    except ExtractionError:
        raise HTTPException(
            status_code=502, detail="Could not create a draft. Please try again."
        ) from None
