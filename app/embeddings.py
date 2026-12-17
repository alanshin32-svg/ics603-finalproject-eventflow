"""Course-gateway embeddings for approved events and search queries."""

import math
import os

import httpx
from dotenv import load_dotenv

MODEL = "text-embedding-3-small"
DIMENSIONS = 1536


def event_text(title: str, kind: str, description: str, announcement: str) -> str:
    return "\n".join((title[:300], kind, description[:2000], announcement[:4000]))


def embed(text: str) -> list[float] | None:
    """Return a usable vector or None if the gateway cannot supply one."""
    load_dotenv()
    gateway = os.getenv("LLM_API_GATEWAY", "").strip().rstrip("/")
    token = os.getenv("LLM_API_TOKEN", "").strip()
    if not gateway or not token:
        return None
    try:
        response = httpx.post(
            f"{gateway}/embeddings",
            headers={"Authorization": f"Bearer {token}"},
            json={"input": text, "model": MODEL, "encoding_format": "float"},
            timeout=8,
        )
        response.raise_for_status()
        vector = [float(x) for x in response.json()["data"][0]["embedding"]]
    except (
        httpx.HTTPError,
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        OverflowError,
    ):
        return None
    if (
        len(vector) != DIMENSIONS
        or not any(vector)
        or not all(map(math.isfinite, vector))
    ):
        return None
    return vector
