"""The 20:00 daily task: a parent still gets one report per child, a group gets ONE combined message."""
from app import group_store as gs
from app import tasks, tech_api
from app.models import ParentSubscription, UserSettings

GROUP = -1005555
STATS = {
    11: {"name": "Ali Valiyev", "total_points": 1200, "global_rank": 7, "weekly_lessons": 5, "weekly_points": 90,
         "weekly_rank": 3, "weekly_exercises": {"correct": 8, "total": 10}, "courses": [], "achievements": []},
    12: {"name": "Bobur Aliyev", "total_points": 800, "global_rank": 12, "weekly_lessons": 2, "weekly_points": 40,
         "weekly_rank": 9, "weekly_exercises": {"correct": 1, "total": 4}, "courses": [], "achievements": []},
}


class Bot:
    sent: list = []

    def __init__(self, token): pass

    def send_message(self, chat_id, text, parse_mode=None):
        Bot.sent.append((chat_id, text))


class Resp:
    def __init__(self, data): self.data = data
    def raise_for_status(self):
        if self.data is None:
            raise RuntimeError("500")
    def json(self): return self.data


def setup(monkeypatch, fail_ids=()):
    Bot.sent = []
    calls = []

    def get(url, headers=None, params=None, timeout=None):
        sid = int(url.rsplit("/", 1)[1])
        calls.append((sid, headers))
        return Resp(None if sid in fail_ids else STATS[sid])
    monkeypatch.setattr(tasks.telebot, "TeleBot", Bot)
    monkeypatch.setattr(tasks.requests, "get", get)
    monkeypatch.setattr(tech_api.requests, "get", get)
    monkeypatch.setattr(tasks.time, "sleep", lambda s: None)
    monkeypatch.setattr(tech_api.time, "sleep", lambda s: None)
    monkeypatch.setattr(tasks, "_append_todays_game_sessions", lambda bot, subs: None)
    return calls


def run():
    tasks.send_daily_reports.apply().get()


def test_a_group_gets_one_combined_message_with_every_linked_student(monkeypatch):
    setup(monkeypatch)
    gs.link_student(GROUP, "7-sinf", 11, "Ali Valiyev")
    gs.link_student(GROUP, "7-sinf", 12, "Bobur Aliyev")
    run()
    to_group = [text for chat, text in Bot.sent if chat == GROUP]
    assert len(to_group) == 1
    assert "Ali Valiyev" in to_group[0] and "Bobur Aliyev" in to_group[0] and "Kunlik hisobot" in to_group[0]


def test_a_parent_still_gets_the_full_report_per_child(db, monkeypatch):
    setup(monkeypatch)
    db.add(ParentSubscription(telegram_id=555, parent_name="P", student_platform_id=11, student_name="Ali Valiyev"))
    db.add(ParentSubscription(telegram_id=555, parent_name="P", student_platform_id=12, student_name="Bobur Aliyev"))
    db.commit()
    run()
    to_parent = [text for chat, text in Bot.sent if chat == 555]
    assert len(to_parent) == 2 and "Ali Valiyev" in to_parent[0] and "Bobur Aliyev" in to_parent[1]


def test_a_student_whose_stats_fail_is_still_named_in_the_group_message(monkeypatch):
    setup(monkeypatch, fail_ids={12})
    gs.link_student(GROUP, "7-sinf", 11, "Ali Valiyev")
    gs.link_student(GROUP, "7-sinf", 12, "Bobur Aliyev")
    run()
    text = [t for c, t in Bot.sent if c == GROUP][0]
    assert "Ali Valiyev" in text and "Bobur Aliyev" in text and "ma'lumot olinmadi" in text


def test_the_group_report_uses_the_group_language(db, monkeypatch):
    setup(monkeypatch)
    gs.link_student(GROUP, "7-sinf", 11, "Ali Valiyev")
    db.add(UserSettings(telegram_id=GROUP, lang="ru"))
    db.commit()
    run()
    assert "Ежедневный отчёт" in [t for c, t in Bot.sent if c == GROUP][0]


def test_the_shared_secret_header_is_sent(monkeypatch):
    calls = setup(monkeypatch)
    gs.link_student(GROUP, "7-sinf", 11, "Ali Valiyev")
    run()
    assert calls and all(h == {"X-Internal-Secret": "test-secret"} for _, h in calls)


def test_an_unlinked_student_is_not_reported(monkeypatch):
    setup(monkeypatch)
    gs.link_student(GROUP, "7-sinf", 11, "Ali Valiyev")
    gs.link_student(GROUP, "7-sinf", 12, "Bobur Aliyev")
    gs.unlink(GROUP, [r for r in gs.list_links(GROUP) if r["student_id"] == 12][0]["sub_id"])
    run()
    text = [t for c, t in Bot.sent if c == GROUP][0]
    assert "Bobur" not in text
