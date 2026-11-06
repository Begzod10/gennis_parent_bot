"""Calls to the tech platform's /bot/* endpoints (they require the shared secret since 2026-09-14)."""
import logging
import time

import requests

from app.config import TECH_API, INTERNAL_SECRET

logger = logging.getLogger(__name__)

HEADERS = {"X-Internal-Secret": INTERNAL_SECRET}


def search_students(q: str) -> list[dict]:
    resp = requests.get(f"{TECH_API}/search-student", params={"q": q}, headers=HEADERS, timeout=10)
    resp.raise_for_status()
    return resp.json()


def fetch_stats(student_id: int) -> dict | None:
    for attempt in range(2):
        try:
            resp = requests.get(f"{TECH_API}/student-stats/{student_id}", headers=HEADERS, timeout=10)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            logger.warning("Stats fetch attempt %d failed for %s: %s", attempt + 1, student_id, e)
            if attempt == 0:
                time.sleep(1)
    return None
