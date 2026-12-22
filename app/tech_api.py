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


class LinkError(Exception):
    """Linking a group failed; `reason` is "invalid" (unknown/used/expired code), "taken" (the chat belongs to
    another teacher) or "unavailable" (the platform did not answer)."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def link_chat(code: str, chat_id: int, title: str | None) -> dict:
    try:
        resp = requests.post(f"{TECH_API}/telegram/link", headers=HEADERS, timeout=10,
                             json={"code": code, "chat_id": chat_id, "chat_title": title})
    except requests.RequestException as e:
        logger.error("link_chat request failed: %s", type(e).__name__)
        raise LinkError("unavailable")
    if resp.status_code == 404:
        raise LinkError("invalid")
    if resp.status_code == 409:
        raise LinkError("taken")
    if not resp.ok:
        logger.error("link_chat failed: HTTP %s", resp.status_code)
        raise LinkError("unavailable")
    return resp.json()


def fetch_chats() -> list[dict] | None:
    """Active Telegram chats and the students each reports on, or None when the platform can't be reached."""
    try:
        resp = requests.get(f"{TECH_API}/telegram/chats", headers=HEADERS, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:  # noqa: BLE001
        logger.error("fetch_chats failed: %s", type(e).__name__)
        return None


def unlink_chat(chat_id: int) -> None:
    """Tell the platform the bot left a chat. Best effort: never raises."""
    try:
        requests.post(f"{TECH_API}/telegram/unlink", headers=HEADERS, timeout=10, json={"chat_id": chat_id}) \
            .raise_for_status()
    except Exception as e:  # noqa: BLE001
        logger.error("unlink_chat failed for %s: %s", chat_id, type(e).__name__)
