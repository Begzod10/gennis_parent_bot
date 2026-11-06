"""One combined daily message for a Telegram group: every linked student in a compact block."""
from html import escape
from typing import Optional

from app.i18n import t

TELEGRAM_LIMIT = 4096
_SAFE_LIMIT = 3900   # headroom for the HTML tags Telegram counts differently


def split_messages(header: str, blocks: list[str], limit: int = _SAFE_LIMIT) -> list[str]:
    """Pack blocks into as few messages as possible, never splitting a block; the header opens the first."""
    messages: list[str] = []
    current = header
    for block in blocks:
        if len(current) + len(block) > limit and current != header:
            messages.append(current)
            current = ""
        current += block
    if current:
        messages.append(current)
    return messages


def _line(lang: str, data: dict) -> str:
    ex = data.get("weekly_exercises") or {}
    return t(
        lang, "grp_student_line",
        name=escape(data.get("name") or "—"),
        total=data.get("total_points", 0), rank=data.get("global_rank", 0),
        lessons=data.get("weekly_lessons", 0),
        correct=ex.get("correct", 0), ex_total=ex.get("total", 0),
        wpts=data.get("weekly_points", 0), wrank=data.get("weekly_rank", 0),
    )


def format_group_daily(lang: str, stats: list[Optional[dict]], date_str: str,
                       missing_names: Optional[list[str]] = None) -> list[str]:
    """The group's daily report as one message (several only if the class is too big for Telegram's limit).

    `stats` are student-stats payloads (None entries are skipped); `missing_names` are students whose stats
    could not be fetched, listed so nobody silently disappears from the report."""
    blocks = [_line(lang, s) for s in stats if s]
    blocks += [t(lang, "grp_student_missing", name=escape(n)) for n in (missing_names or [])]
    return split_messages(t(lang, "grp_daily_header", date=date_str), blocks)
