"""One combined daily message for a Telegram group, in three ranked sections: today's projects, today's
exercises, and the overall points ranking. Students with nothing to show in a section are left out of it."""
from html import escape
from typing import Optional

from app.i18n import t

TELEGRAM_LIMIT = 4096
_SAFE_LIMIT = 3900   # headroom for the HTML tags Telegram counts differently
_MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}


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


def _rank(n: int) -> str:
    return _MEDALS.get(n, f"{n}.")


def _num(d: dict, key: str, sub: str) -> int:
    return int(((d.get(key) or {}).get(sub)) or 0)


def _name(d: dict) -> str:
    return escape(d.get("name") or "—")


def _finished_courses(d: dict) -> tuple[int, int]:
    """(finished, counted): a course is finished when every lesson is done; courses without lessons are ignored."""
    courses = [c for c in (d.get("courses") or []) if (c.get("lessons_total") or 0) > 0]
    done = sum(1 for c in courses if (c.get("lessons_completed") or 0) >= c["lessons_total"])
    return done, len(courses)


def _section(lang: str, heading: str, rows: list[str]) -> list[str]:
    """Rows as blocks, the heading glued to the first row so a heading is never stranded at a message end."""
    if not rows:
        return []
    return [heading + rows[0]] + rows[1:]


def _by_name(d: dict) -> str:
    return (d.get("name") or "").lower()


def _projects(lang: str, stats: list[dict]) -> list[str]:
    active = [d for d in stats if _num(d, "daily_projects", "submitted") or _num(d, "daily_projects", "points")]
    active.sort(key=lambda d: (-_num(d, "daily_projects", "points"), -_num(d, "daily_projects", "submitted"), _by_name(d)))
    rows = []
    for i, d in enumerate(active, 1):
        sub, pts = _num(d, "daily_projects", "submitted"), _num(d, "daily_projects", "points")
        key = "grp_row_proj_graded" if sub and pts else "grp_row_proj_pending" if sub else "grp_row_proj_graded_old"
        rows.append(t(lang, key, rank=_rank(i), name=_name(d), submitted=sub, points=pts))
    return _section(lang, t(lang, "grp_sec_projects"), rows)


def _exercises(lang: str, stats: list[dict]) -> list[str]:
    active = [d for d in stats if _num(d, "daily_exercises", "total")]
    active.sort(key=lambda d: (-_num(d, "daily_exercises", "points"), -_num(d, "daily_exercises", "correct"), _by_name(d)))
    rows = [t(lang, "grp_row_ex", rank=_rank(i), name=_name(d), correct=_num(d, "daily_exercises", "correct"),
              total=_num(d, "daily_exercises", "total"), points=_num(d, "daily_exercises", "points"))
            for i, d in enumerate(active, 1)]
    return _section(lang, t(lang, "grp_sec_exercises"), rows)


def _total(lang: str, stats: list[dict]) -> list[str]:
    ranked = sorted(stats, key=lambda d: (-(d.get("total_points") or 0), _by_name(d)))
    rows = []
    for i, d in enumerate(ranked, 1):
        row = t(lang, "grp_row_total", rank=_rank(i), name=_name(d), total=d.get("total_points") or 0)
        done, n = _finished_courses(d)
        if n:
            row += t(lang, "grp_row_courses", done=done, n=n)
        rows.append(row)
    return _section(lang, t(lang, "grp_sec_total"), rows)


def format_group_daily(lang: str, stats: list[Optional[dict]], date_str: str,
                       missing_names: Optional[list[str]] = None) -> list[str]:
    """The group's daily report (one message; several only if the class is too big for Telegram's limit).

    `stats` are student-stats payloads (None entries are skipped); `missing_names` are students whose stats
    could not be fetched, listed so nobody silently disappears from the report."""
    ok = [s for s in stats if s]
    blocks = _projects(lang, ok) + _exercises(lang, ok) + _total(lang, ok)
    blocks += [t(lang, "grp_student_missing", name=escape(n)) for n in (missing_names or [])]
    return split_messages(t(lang, "grp_daily_header", date=date_str), blocks)
