"""One combined daily message for a Telegram group, in three ranked sections: today's projects, today's
exercises, and the overall points ranking. Students with nothing to show in a section are left out of it."""
from datetime import date, datetime, timezone
from html import escape
from typing import Optional
from zoneinfo import ZoneInfo

from app.i18n import t

TELEGRAM_LIMIT = 4096
_SAFE_LIMIT = 3900   # headroom for the HTML tags Telegram counts differently
_MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}
_TASHKENT = ZoneInfo("Asia/Tashkent")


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
        comment = _comment(lang, d)
        if comment:
            row += t(lang, "grp_cm_line", text=comment)
        done, n = _finished_courses(d)
        if n:
            row += t(lang, "grp_row_courses", done=done, n=n)
        rows.append(row)
    return _section(lang, t(lang, "grp_sec_total"), rows)


# ── comments (rule-based). Every field past the original payload is optional: an older platform simply yields
#    fewer comment parts, never an error. ──

def _pct(correct: int, total: int) -> int:
    return round(100 * correct / total)


def _accuracy_level(pct: int) -> str:
    return "good" if pct >= 80 else "mid" if pct >= 50 else "low"


_LEVEL_EMOJI = {"good": "🟢", "mid": "🟡", "low": "🔴"}


def _comment_parts(lang: str, d: dict) -> list[str]:
    parts = []
    correct, total = _num(d, "daily_exercises", "correct"), _num(d, "daily_exercises", "total")
    if total:
        pct = _pct(correct, total)
        parts.append(t(lang, f"grp_cm_ex_{_accuracy_level(pct)}", pct=pct, correct=correct, total=total))
    approved, rejected = _num(d, "daily_projects", "approved"), _num(d, "daily_projects", "rejected")
    pending = _num(d, "daily_projects", "pending")
    if approved:
        grades = [escape(str(g)) for g in ((d.get("daily_projects") or {}).get("grades") or [])]
        parts.append(t(lang, "grp_cm_proj_ok", n=approved, grades=f" ({', '.join(grades)})" if grades else ""))
    if rejected:
        parts.append(t(lang, "grp_cm_proj_back", n=rejected))
    if pending and (parts or _num(d, "daily_projects", "submitted")):
        parts.append(t(lang, "grp_cm_proj_wait", n=pending))
    if not parts and (d.get("daily_points") or 0) > 0:
        parts.append(t(lang, "grp_cm_points", points=d["daily_points"]))
    if not parts and _num(d, "daily_projects", "submitted"):
        parts.append(t(lang, "grp_cm_proj_wait", n=_num(d, "daily_projects", "submitted")))
    return parts


def _comment(lang: str, d: dict) -> str:
    return " · ".join(_comment_parts(lang, d))


def _active_today(d: dict) -> bool:
    return bool(_num(d, "daily_exercises", "total") or _num(d, "daily_projects", "submitted")
                or _num(d, "daily_projects", "points") or _num(d, "daily_projects", "approved")
                or _num(d, "daily_projects", "rejected") or (d.get("daily_points") or 0) > 0)


def _last_active_day(d: dict) -> Optional[date]:
    raw = d.get("last_active_at")
    if not raw:
        return None
    try:
        ts = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except ValueError:
        return None
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(_TASHKENT).date()


def _idle(lang: str, stats: list[dict], today: Optional[date]) -> list[str]:
    idle = sorted((d for d in stats if not _active_today(d)), key=_by_name)
    rows = []
    for d in idle:
        last = _last_active_day(d)
        if last is None or today is None:
            rows.append(t(lang, "grp_idle_unknown", name=_name(d)))
            continue
        days = (today - last).days
        key = "grp_idle_today" if days <= 0 else "grp_idle_yesterday" if days == 1 else "grp_idle_days"
        rows.append(t(lang, key, name=_name(d), days=days))
    return _section(lang, t(lang, "grp_sec_idle", n=len(idle)), rows)


def _parse_date(date_str: str) -> Optional[date]:
    try:
        return datetime.strptime(date_str, "%d.%m.%Y").date()
    except ValueError:
        return None


def format_group_daily(lang: str, stats: list[Optional[dict]], date_str: str,
                       missing_names: Optional[list[str]] = None) -> list[str]:
    """The group's daily report (one message; several only if the class is too big for Telegram's limit).

    `stats` are student-stats payloads (None entries are skipped); `missing_names` are students whose stats
    could not be fetched, listed so nobody silently disappears from the report."""
    ok = [s for s in stats if s]
    blocks = _projects(lang, ok) + _exercises(lang, ok) + _total(lang, ok) + _idle(lang, ok, _parse_date(date_str))
    blocks += [t(lang, "grp_student_missing", name=escape(n)) for n in (missing_names or [])]
    return split_messages(t(lang, "grp_daily_header", date=date_str), blocks)


# ── Sunday weekly group report ──

def _weekly_active(d: dict) -> bool:
    wp = d.get("weekly_projects") or {}
    return bool((d.get("weekly_points") or 0) > 0 or _num(d, "weekly_exercises", "total")
                or (d.get("weekly_active_days") or 0) > 0 or any((wp.get(k) or 0) for k in wp))


def _weekly_row(lang: str, rank: int, d: dict) -> str:
    details = ""
    if d.get("weekly_active_days") is not None:
        details += t(lang, "grp_wk_days", days=d["weekly_active_days"])
    correct, total = _num(d, "weekly_exercises", "correct"), _num(d, "weekly_exercises", "total")
    if total:
        pct = _pct(correct, total)
        details += f" · {_LEVEL_EMOJI[_accuracy_level(pct)]} {pct}%"
    wp = d.get("weekly_projects")
    if wp and any((wp.get(k) or 0) for k in ("submitted", "approved", "rejected")):
        details += f" · 📦 {int(wp.get('submitted') or 0)}: {int(wp.get('approved') or 0)}✅"
        if wp.get("rejected"):
            details += f" {int(wp['rejected'])}↩️"
    return t(lang, "grp_wk_row", rank=f"{rank}.", name=_name(d), points=d.get("weekly_points") or 0, details=details)


def _most_improved(stats: list[dict]) -> Optional[dict]:
    known = [d for d in stats if d.get("last_week_points") is not None]
    if not known:
        return None
    best = max(known, key=lambda d: ((d.get("weekly_points") or 0) - d["last_week_points"], -len(_by_name(d))))
    return best if (best.get("weekly_points") or 0) - best["last_week_points"] > 0 else None


def format_group_weekly(lang: str, stats: list[Optional[dict]], week_label: str,
                        missing_names: Optional[list[str]] = None) -> list[str]:
    """The group's Sunday report on THIS week: top 3 by points gained, the most improved vs last week, a line per
    active student, and who did nothing. Fields an older platform lacks are simply left out."""
    ok = [s for s in stats if s]
    active = sorted((d for d in ok if _weekly_active(d)), key=lambda d: (-(d.get("weekly_points") or 0), _by_name(d)))
    blocks: list[str] = []
    top = [d for d in active if (d.get("weekly_points") or 0) > 0][:3]
    blocks += _section(lang, t(lang, "grp_wk_sec_top"),
                       [t(lang, "grp_wk_top_row", rank=_rank(i), name=_name(d), points=d["weekly_points"])
                        for i, d in enumerate(top, 1)])
    best = _most_improved(ok)
    if best:
        blocks.append(t(lang, "grp_wk_improved", name=_name(best), prev=best["last_week_points"],
                        now=best.get("weekly_points") or 0,
                        delta=(best.get("weekly_points") or 0) - best["last_week_points"]))
    blocks += _section(lang, t(lang, "grp_wk_sec_all"), [_weekly_row(lang, i, d) for i, d in enumerate(active, 1)])
    idle = sorted((d for d in ok if not _weekly_active(d)), key=_by_name)
    if idle:
        blocks.append(t(lang, "grp_wk_sec_idle", n=len(idle)) + ", ".join(_name(d) for d in idle) + "\n")
    blocks += [t(lang, "grp_student_missing", name=escape(n)) for n in (missing_names or [])]
    return split_messages(t(lang, "grp_weekly_header", week=week_label), blocks)
