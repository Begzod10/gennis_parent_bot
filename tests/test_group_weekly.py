"""Sunday 20:00 weekly group report: top 3 by points gained THIS week, a line per active student (points, active
days, exercise accuracy, projects), the most improved vs last week, and who did nothing this week."""
from app import tasks, tech_api
from app.celery_app import celery
from app.group_report import format_group_weekly
from app.models import UserSettings

WEEK = "15–21.12.2026"


def W(name, pts=0, days=None, ex=(0, 0), proj=None, last=None, total=0):
    d = {"name": name, "total_points": total, "weekly_points": pts, "courses": [],
         "weekly_exercises": {"correct": ex[0], "total": ex[1]}}
    if days is not None:
        d["weekly_active_days"] = days
    if proj is not None:
        d["weekly_projects"] = dict(zip(("submitted", "approved", "rejected"), proj))
    if last is not None:
        d["last_week_points"] = last
    return d


def text(lang, stats, missing=None):
    return "".join(format_group_weekly(lang, stats, WEEK, missing))


CLASS = [
    W("Avazbek", 1259, 2, (56, 110), (12, 12, 0), last=813, total=11069),
    W("Javohir", 1188, 3, (115, 157), (14, 14, 0), last=551, total=31415),
    W("Afruzbek", 930, 2, (38, 44), (9, 9, 0), last=202, total=21549),
    W("Sandugash", 98, 1, (6, 6), (2, 1, 1), last=98),
    W("Begzod", 0, 0, (0, 0), (0, 0, 0), last=0, total=14036),
    W("Visola", 0, 0, (0, 0), (0, 0, 0), last=298),
]


def test_top_three_by_points_this_week_not_total():
    t = text("uz", CLASS)
    top = t[t.index("🏅"):t.index("📈")]
    assert top.index("Avazbek") < top.index("Javohir") < top.index("Afruzbek")
    assert "Sandugash" not in top and "+1259" in top


def test_most_improved_vs_last_week():
    t = text("uz", CLASS)
    line = next(ln for ln in t.split("\n") if "📈" in ln)
    assert "Afruzbek" in line and "202 → 930" in line and "+728" in line


def test_a_line_per_active_student_with_days_accuracy_and_projects():
    t = text("uz", CLASS)
    row = next(ln for ln in t.split("\n") if "<b>Avazbek</b>" in ln and "2/7" in ln)
    assert "1259" in row and "🟡 51%" in row and "📦 12" in row and "12✅" in row
    row = next(ln for ln in t.split("\n") if "<b>Sandugash</b>" in ln and "/7" in ln)
    assert "🟢 100%" in row and "1✅" in row and "1↩️" in row


def test_idle_students_this_week_are_listed_together():
    t = text("uz", CLASS)
    idle = t[t.index("💤"):]
    assert "(2)" in idle and "Begzod" in idle and "Visola" in idle and "Avazbek" not in idle


def test_without_last_week_points_there_is_no_most_improved_line():
    t = text("uz", [W("A", 100), W("B", 50)])
    assert "📈" not in t and "🏅" in t


def test_nobody_improved_means_no_line():
    t = text("uz", [W("A", 100, last=200), W("B", 50, last=60)])
    assert "📈" not in t


def test_an_old_platform_payload_still_works():
    t = text("uz", [{"name": "Ali", "weekly_points": 40, "weekly_exercises": {"correct": 1, "total": 2}},
                    {"name": "Vali", "weekly_points": 0}])
    assert "Ali" in t and "50%" in t and "/7" not in t and "Vali" in t[t.index("💤"):]


def test_missing_students_are_named_and_russian_wording():
    t = text("ru", CLASS, missing=["Yoq"])
    assert "Еженедельный отчёт" in t and "Yoq" in t and "Самый большой рост" in t


def test_40_students_fit():
    many = [W(f"O'quvchi {i}", 1000 - i, 5, (8, 10), (3, 2, 1), last=500) for i in range(25)]
    many += [W(f"Jim {i}") for i in range(15)]
    parts = format_group_weekly("uz", many, WEEK)
    assert len(parts) <= 2 and all(len(p) <= 4096 for p in parts)


# ---- the celery task ----

class Bot:
    sent: list = []

    def __init__(self, token): pass

    def send_message(self, chat_id, text, parse_mode=None):
        Bot.sent.append((chat_id, text))


def test_the_weekly_group_task_sends_one_report_per_chat_in_its_language(db, monkeypatch):
    stats = {11: W("Ali", 300, 4, (8, 10), (1, 1, 0), last=100), 12: W("Vali")}
    Bot.sent = []
    monkeypatch.setattr(tasks.telebot, "TeleBot", Bot)
    monkeypatch.setattr(tasks.time, "sleep", lambda s: None)
    monkeypatch.setattr(tech_api, "fetch_stats", lambda sid: stats.get(sid))
    monkeypatch.setattr(tasks.tech_api, "fetch_chats", lambda: [
        {"chat_id": -100, "title": "A", "students": [{"id": 11, "name": "Ali"}, {"id": 12, "name": "Vali"}]},
        {"chat_id": -200, "title": "B", "students": [{"id": 13, "name": "Yoq"}]},
        {"chat_id": -300, "title": "C", "students": []},
    ])
    db.add(UserSettings(telegram_id=-200, lang="ru"))
    db.commit()
    tasks.send_weekly_group_reports.apply().get()
    by_chat = {c: t for c, t in Bot.sent}
    assert set(by_chat) == {-100, -200}
    assert "Haftalik hisobot" in by_chat[-100] and "Ali" in by_chat[-100]
    assert "Еженедельный отчёт" in by_chat[-200] and "Yoq" in by_chat[-200]


def test_the_weekly_group_task_skips_quietly_when_the_platform_is_down(monkeypatch):
    Bot.sent = []
    monkeypatch.setattr(tasks.telebot, "TeleBot", Bot)
    monkeypatch.setattr(tasks.tech_api, "fetch_chats", lambda: None)
    tasks.send_weekly_group_reports.apply().get()
    assert Bot.sent == []


def test_it_is_scheduled_on_sunday_at_2005_right_after_the_daily_group_report():
    entry = next(e for e in celery.conf.beat_schedule.values()
                 if e["task"] == "app.tasks.send_weekly_group_reports")
    s = entry["schedule"]
    assert s.hour == {20} and s.minute == {5} and s.day_of_week == {0}


def test_the_week_label_runs_monday_to_sunday():
    from datetime import date
    assert tasks._week_label(date(2026, 12, 20)) == "14–20.12.2026"
    assert tasks._week_label(date(2027, 1, 3)) == "28.12–03.01.2027"
