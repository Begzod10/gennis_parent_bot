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


MAX_COURSE_LINES = 5   # a student enrolled in many courses must not blow up the group message


def _courses(lang: str, data: dict) -> str:
    """Finished / in-progress courses. A course counts as finished when every lesson is completed;
    courses without lessons are ignored (nothing to finish)."""
    courses = [c for c in (data.get("courses") or []) if (c.get("lessons_total") or 0) > 0]
    if not courses:
        return t(lang, "grp_courses_none")
    done = [c for c in courses if (c.get("lessons_completed") or 0) >= c["lessons_total"]]
    going = [c for c in courses if c not in done]
    going.sort(key=lambda c: (c.get("lessons_completed") or 0) / c["lessons_total"], reverse=True)
    out = t(lang, "grp_courses_head", done=len(done), n=len(courses))
    lines = [t(lang, "grp_course_done", title=escape(c.get("title") or "—")) for c in done]
    for c in going:
        total, got = c["lessons_total"], min(c.get("lessons_completed") or 0, c["lessons_total"])
        lines.append(t(lang, "grp_course_prog", title=escape(c.get("title") or "—"),
                       done=got, total=total, pct=round(100 * got / total)))
    out += "".join(lines[:MAX_COURSE_LINES])
    if len(lines) > MAX_COURSE_LINES:
        out += t(lang, "grp_courses_more", n=len(lines) - MAX_COURSE_LINES)
    return out


def _line(lang: str, data: dict) -> str:
    ex = data.get("weekly_exercises") or {}
    return t(
        lang, "grp_student_line",
        name=escape(data.get("name") or "—"),
        total=data.get("total_points", 0), rank=data.get("global_rank", 0),
        lessons=data.get("weekly_lessons", 0),
        correct=ex.get("correct", 0), ex_total=ex.get("total", 0),
        wpts=data.get("weekly_points", 0), wrank=data.get("weekly_rank", 0),
    ) + _courses(lang, data)


def format_group_daily(lang: str, stats: list[Optional[dict]], date_str: str,
                       missing_names: Optional[list[str]] = None) -> list[str]:
    """The group's daily report as one message (several only if the class is too big for Telegram's limit).

    `stats` are student-stats payloads (None entries are skipped); `missing_names` are students whose stats
    could not be fetched, listed so nobody silently disappears from the report."""
    blocks = [_line(lang, s) for s in stats if s]
    blocks += [t(lang, "grp_student_missing", name=escape(n)) for n in (missing_names or [])]
    return split_messages(t(lang, "grp_daily_header", date=date_str), blocks)
