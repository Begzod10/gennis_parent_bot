"""The 20:00 daily task: a parent still gets one report per child; each platform-linked group gets ONE combined
message about the students its teacher selected."""
from app import tasks, tech_api
from app.models import ParentSubscription, UserSettings

GROUP, OTHER_GROUP = -1005555, -1006666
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


def platform(*chats):
    return list(chats)


def chat(chat_id, title, *student_ids):
    return {"chat_id": chat_id, "title": title,
            "students": [{"id": i, "name": STATS[i]["name"]} for i in student_ids]}


def setup(monkeypatch, chats, fail_ids=()):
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
    monkeypatch.setattr(tasks.tech_api, "fetch_chats", lambda: chats)
    return calls


def run():
    tasks.send_daily_reports.apply().get()


def to(chat_id):
    return [text for c, text in Bot.sent if c == chat_id]


def test_each_platform_chat_gets_one_combined_message_with_its_students(monkeypatch):
    setup(monkeypatch, platform(chat(GROUP, "7-A", 11, 12), chat(OTHER_GROUP, "8-B", 12)))
    run()
    assert len(to(GROUP)) == 1
    assert "Ali Valiyev" in to(GROUP)[0] and "Bobur Aliyev" in to(GROUP)[0] and "Kunlik hisobot" in to(GROUP)[0]
    assert len(to(OTHER_GROUP)) == 1 and "Ali Valiyev" not in to(OTHER_GROUP)[0]


def test_a_chat_with_no_selected_students_gets_nothing(monkeypatch):
    setup(monkeypatch, platform(chat(GROUP, "7-A")))
    run()
    assert to(GROUP) == []


def test_when_the_platform_is_unavailable_groups_are_skipped_and_parents_still_get_reports(db, monkeypatch):
    setup(monkeypatch, None)
    db.add(ParentSubscription(telegram_id=555, parent_name="P", student_platform_id=11, student_name="Ali Valiyev"))
    db.commit()
    run()
    assert len(to(555)) == 1 and "Ali Valiyev" in to(555)[0]
    assert to(GROUP) == []


def test_a_parent_still_gets_the_full_report_per_child(db, monkeypatch):
    setup(monkeypatch, platform())
    db.add(ParentSubscription(telegram_id=555, parent_name="P", student_platform_id=11, student_name="Ali Valiyev"))
    db.add(ParentSubscription(telegram_id=555, parent_name="P", student_platform_id=12, student_name="Bobur Aliyev"))
    db.commit()
    run()
    assert len(to(555)) == 2 and "Ali Valiyev" in to(555)[0] and "Bobur Aliyev" in to(555)[1]


def test_a_student_whose_stats_fail_is_still_named(monkeypatch):
    setup(monkeypatch, platform(chat(GROUP, "7-A", 11, 12)), fail_ids={12})
    run()
    text = to(GROUP)[0]
    assert "Ali Valiyev" in text and "Bobur Aliyev" in text and "ma'lumot olinmadi" in text


def test_the_group_language_comes_from_user_settings(db, monkeypatch):
    setup(monkeypatch, platform(chat(GROUP, "7-A", 11)))
    db.add(UserSettings(telegram_id=GROUP, lang="ru"))
    db.commit()
    run()
    assert "Ежедневный отчёт" in to(GROUP)[0]


def test_legacy_group_rows_are_not_reported_any_more(db, monkeypatch):
    setup(monkeypatch, platform())
    db.add(ParentSubscription(telegram_id=GROUP, parent_name="7-sinf", student_platform_id=11, student_name="Ali Valiyev"))
    db.commit()
    run()
    assert to(GROUP) == []


def test_the_shared_secret_header_is_sent(monkeypatch):
    calls = setup(monkeypatch, platform(chat(GROUP, "7-A", 11)))
    run()
    assert calls and all(h == {"X-Internal-Secret": "test-secret"} for _, h in calls)
