"""Group chat handlers, driven the way production drives them: one Update in, the FIRST bot call captured."""
from typing import Optional

import pytest
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.methods.base import TelegramMethod
from aiogram.types import Update

from app import group_store as gs
from app.handlers import group as grp
from app.handlers.group import router as group_router
from app.handlers.start import router as start_router

GROUP = -1001111
ADMIN, MEMBER = 42, 77
ALI = {"id": 11, "name": "Ali Valiyev"}


class Cap(AiohttpSession):
    def __init__(self):
        super().__init__()
        self.captured: Optional[TelegramMethod] = None

    async def make_request(self, bot, method, timeout=None):
        if self.captured is None:
            self.captured = method
        return None

    async def close(self):
        pass


DP = Dispatcher(storage=MemoryStorage())      # module-level routers attach to exactly one dispatcher
DP.include_router(group_router)
DP.include_router(start_router)


async def feed(data: dict):
    session = Cap()
    bot = Bot("123456:TEST", session=session)
    await DP.feed_update(bot, Update.model_validate({"update_id": 1, **data}))
    return session.captured


def message(text, *, user=ADMIN, chat=GROUP, chat_type="supergroup", sender_chat=None):
    ents = []
    if text.startswith("/"):
        ents = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
    m = {"message_id": 5, "date": 1700000000, "text": text, "entities": ents,
         "chat": {"id": chat, "type": chat_type, "title": "7-sinf"},
         "from": {"id": user, "is_bot": False, "first_name": "U"}}
    if sender_chat:
        m["sender_chat"] = {"id": sender_chat, "type": "supergroup", "title": "7-sinf"}
    return {"message": m}


def callback(data, *, user=ADMIN):
    return {"callback_query": {
        "id": "cb1", "chat_instance": "ci", "data": data, "from": {"id": user, "is_bot": False, "first_name": "U"},
        "message": {"message_id": 9, "date": 1700000000, "text": "x", "chat": {"id": GROUP, "type": "supergroup", "title": "7-sinf"}},
    }}


@pytest.fixture(autouse=True)
def api(monkeypatch):
    admins = {ADMIN}

    async def is_admin(chat_id, user_id):
        return user_id in admins
    monkeypatch.setattr(grp, "_is_admin", is_admin)
    monkeypatch.setattr(grp, "search_students", lambda q: [ALI] if "ali" in q.lower() else [])
    monkeypatch.setattr(grp, "fetch_stats", lambda sid: {"name": ALI["name"]} if sid == 11 else None)
    return admins


def buttons(method):
    return [b.callback_data for row in method.reply_markup.inline_keyboard for b in row]


async def test_a_non_admin_cannot_link_anyone():
    m = await feed(message("/qosh Ali", user=MEMBER))
    assert "faqat guruh adminlari" in m.text.lower()
    assert gs.list_links(GROUP) == []


async def test_qosh_without_a_name_explains_the_usage():
    assert "/qosh Ali Valiyev" in (await feed(message("/qosh"))).text


async def test_qosh_offers_the_matching_students_as_buttons():
    m = await feed(message("/qosh Ali"))
    assert buttons(m) == ["gadd:11"] and "1" in m.text


async def test_qosh_with_no_match_says_so():
    assert "topilmadi" in (await feed(message("/qosh Zzz"))).text


async def test_tapping_a_student_links_it_to_the_group():
    m = await feed(callback("gadd:11"))
    assert "bog'landi" in m.text and "Ali Valiyev" in m.text
    assert [r["student_id"] for r in gs.list_links(GROUP)] == [11]


async def test_a_non_admin_tap_links_nothing():
    m = await feed(callback("gadd:11", user=MEMBER))
    assert m.show_alert is True
    assert gs.list_links(GROUP) == []


async def test_linking_the_same_student_twice_says_already_linked():
    await feed(callback("gadd:11"))
    assert "allaqachon" in (await feed(callback("gadd:11"))).text
    assert len(gs.list_links(GROUP)) == 1


async def test_royxat_lists_the_linked_students_for_anyone():
    gs.link_student(GROUP, "7-sinf", 11, "Ali Valiyev")
    m = await feed(message("/royxat", user=MEMBER))
    assert "Ali Valiyev" in m.text and "1" in m.text
    gs.unlink(GROUP, gs.list_links(GROUP)[0]["sub_id"])
    assert "Hali o'quvchi bog'lanmagan" in (await feed(message("/royxat", user=MEMBER))).text


async def test_ochir_removes_a_student_after_a_tap():
    gs.link_student(GROUP, "7-sinf", 11, "Ali Valiyev")
    sub_id = gs.list_links(GROUP)[0]["sub_id"]
    assert buttons(await feed(message("/ochir"))) == [f"gdel:{sub_id}"]
    assert "chiqarildi" in (await feed(callback(f"gdel:{sub_id}"))).text
    assert gs.list_links(GROUP) == []


async def test_a_non_admin_cannot_remove():
    gs.link_student(GROUP, "7-sinf", 11, "Ali Valiyev")
    sub_id = gs.list_links(GROUP)[0]["sub_id"]
    assert (await feed(callback(f"gdel:{sub_id}", user=MEMBER))).show_alert is True
    assert len(gs.list_links(GROUP)) == 1


async def test_til_switches_the_group_language_back_and_forth():
    assert "Русский" in (await feed(message("/til"))).text
    assert "O'zbek" in (await feed(message("/til"))).text


async def test_a_command_addressed_to_another_bot_is_ignored_but_ours_works():
    assert await feed(message("/qosh@other_bot Ali")) is None
    m = await feed(message("/qosh@gennis_parent_bot Ali"))
    assert buttons(m) == ["gadd:11"]


async def test_an_anonymous_admin_is_an_admin():
    m = await feed(message("/qosh Ali", user=1087968824, sender_chat=GROUP))
    assert buttons(m) == ["gadd:11"]


async def test_help_and_start_in_a_group_show_the_commands():
    for cmd in ("/start", "/help", "/yordam"):
        assert "/qosh" in (await feed(message(cmd, user=MEMBER))).text


async def test_the_bot_being_added_to_a_group_introduces_itself():
    m = await feed({"my_chat_member": {
        "chat": {"id": GROUP, "type": "supergroup", "title": "7-sinf"}, "date": 1700000000,
        "from": {"id": ADMIN, "is_bot": False, "first_name": "U"},
        "old_chat_member": {"status": "left", "user": {"id": 1, "is_bot": True, "first_name": "B"}},
        "new_chat_member": {"status": "member", "user": {"id": 1, "is_bot": True, "first_name": "B"}}}})
    assert m.chat_id == GROUP and "/qosh" in m.text


async def test_private_menu_buttons_do_nothing_in_a_group():
    assert await feed(message("🔍 Farzandimni qidirish", user=MEMBER)) is None


async def test_the_private_flow_still_works_and_group_commands_do_not_run_in_private(monkeypatch):
    m = await feed(message("/start", user=ADMIN, chat=ADMIN, chat_type="private"))
    assert m is not None and "/qosh" not in m.text          # the private welcome, not the group intro
    searched = []
    monkeypatch.setattr(grp, "search_students", lambda q: searched.append(q) or [ALI])
    await feed(message("/qosh Ali", user=ADMIN, chat=ADMIN, chat_type="private"))
    assert searched == []                                   # the group handler never ran


def test_is_group_admin_reads_the_chat_member_status(monkeypatch):
    class R:
        def __init__(self, status): self.status = status
        def raise_for_status(self): pass
        def json(self): return {"ok": True, "result": {"status": self.status}}
    for status, expected in (("creator", True), ("administrator", True), ("member", False), ("left", False)):
        monkeypatch.setattr(grp.requests, "post", lambda *a, _s=status, **k: R(_s))
        assert grp.is_group_admin(GROUP, 5) is expected
