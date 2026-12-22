"""Games digest, per-session push and weekly ranking go to parents only: a leftover active group row (made with
the retired /qosh command, negative chat id) must never receive them, whether or not the cleanup script ran.
Also: no failure log line may carry the bot token (requests puts the request URL into connection errors)."""
import logging

from app import tasks
from app.models import ParentSubscription

LEGACY, PARENT = -100200, 555
TOKEN_URL_ERROR = "HTTPSConnectionPool(host='api.telegram.org'): url: /bot123456:TEST/sendMessage (timed out)"


class Bot:
    sent: list = []
    fail = False

    def __init__(self, token): pass

    def send_message(self, chat_id, text, parse_mode=None):
        if Bot.fail:
            raise RuntimeError(TOKEN_URL_ERROR)
        Bot.sent.append(chat_id)


class Resp:
    def __init__(self, data): self.data = data
    def raise_for_status(self): pass
    def json(self): return self.data


SUMMARY = {"session": {"title": "Viktorina"},
           "leaderboard": [{"student_id": 11, "answered_count": 3, "rank": 1, "total_points": 9, "full_name": "Ali"}]}


def rows(db):
    db.add(ParentSubscription(telegram_id=PARENT, parent_name="P", student_platform_id=11, student_name="Ali"))
    db.add(ParentSubscription(telegram_id=LEGACY, parent_name="g", student_platform_id=11, student_name="Ali"))
    db.commit()


def setup(monkeypatch):
    Bot.sent, Bot.fail = [], False
    monkeypatch.setattr(tasks.telebot, "TeleBot", Bot)
    monkeypatch.setattr(tasks.time, "sleep", lambda s: None)
    monkeypatch.setattr(tasks, "_fetch_session_summary", lambda sid: SUMMARY)


def test_the_weekly_ranking_skips_legacy_group_rows(db, monkeypatch):
    setup(monkeypatch)
    rows(db)
    monkeypatch.setattr(tasks.requests, "get", lambda *a, **k: Resp({"exercise_ranking": [], "project_ranking": []}))
    tasks.send_weekly_reports.apply().get()
    assert Bot.sent == [PARENT]


def test_the_session_push_skips_legacy_group_rows(db, monkeypatch):
    setup(monkeypatch)
    rows(db)
    tasks.send_game_session_report.apply(args=[1]).get()
    assert Bot.sent == [PARENT]


def test_the_daily_games_digest_skips_legacy_group_rows(monkeypatch):
    setup(monkeypatch)
    monkeypatch.setattr(tasks.requests, "get", lambda *a, **k: Resp({"sessions": [{"session_id": 1}]}))
    subs = [{"telegram_id": PARENT, "student_platform_id": 11, "student_name": "Ali", "lang": "uz"},
            {"telegram_id": LEGACY, "student_platform_id": 11, "student_name": "Ali", "lang": "uz"}]
    tasks._append_todays_game_sessions(Bot("t"), subs)
    assert Bot.sent == [PARENT]


def test_send_failures_never_log_the_bot_token(db, monkeypatch, caplog):
    setup(monkeypatch)
    Bot.fail = True
    db.add(ParentSubscription(telegram_id=PARENT, parent_name="P", student_platform_id=11, student_name="Ali"))
    db.commit()
    monkeypatch.setattr(tasks.requests, "get", lambda *a, **k: Resp({"exercise_ranking": [], "project_ranking": [],
                                                                      "name": "Ali", "sessions": [{"session_id": 1}]}))
    monkeypatch.setattr(tasks.tech_api.requests, "get", lambda *a, **k: Resp({"name": "Ali", "courses": [], "achievements": []}))
    monkeypatch.setattr(tasks.tech_api, "fetch_chats", lambda: [])
    with caplog.at_level(logging.DEBUG):
        tasks.send_weekly_reports.apply().get()
        tasks.send_game_session_report.apply(args=[1]).get()
        tasks.send_daily_reports.apply().get()
        tasks._append_todays_game_sessions(Bot("t"), [{"telegram_id": PARENT, "student_platform_id": 11,
                                                       "student_name": "Ali", "lang": "uz"}])
    assert "123456:TEST" not in caplog.text and "api.telegram.org" not in caplog.text
    assert "Failed to send" in caplog.text or "Send failed" in caplog.text                  # the failures were logged
