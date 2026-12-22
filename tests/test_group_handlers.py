"""Group chat handlers, driven the way production drives them: one Update in, the FIRST bot call captured."""
from typing import Optional

import pytest
from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.methods.base import TelegramMethod
from aiogram.types import Update

from app.handlers import group as grp
from app.handlers.group import router as group_router
from app.handlers.start import router as start_router
from app.tech_api import LinkError

GROUP = -1001111
ADMIN, MEMBER = 42, 77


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


def member_update(old, new, chat_type="supergroup"):
    def member(status):
        m = {"status": status, "user": {"id": 1, "is_bot": True, "first_name": "B"}}
        if status == "kicked":
            m["until_date"] = 0                       # required by Telegram's ChatMemberBanned
        return m
    return {"my_chat_member": {
        "chat": {"id": GROUP, "type": chat_type, "title": "7-sinf"}, "date": 1700000000,
        "from": {"id": ADMIN, "is_bot": False, "first_name": "U"},
        "old_chat_member": member(old), "new_chat_member": member(new)}}


@pytest.fixture(autouse=True)
def api(monkeypatch):
    state = {"linked": [], "unlinked": [], "chats": [], "admins": {ADMIN}}

    def link_chat(code, chat_id, title):
        state["linked"].append((code, chat_id, title))
        if code == "bad":
            raise LinkError("invalid")
        if code == "taken":
            raise LinkError("taken")
        if code == "down":
            raise LinkError("unavailable")
        return {"ok": True, "teacher_name": "Ustoz <A>"}

    async def is_admin(chat_id, user_id):
        return user_id in state["admins"]
    monkeypatch.setattr(grp, "link_chat", link_chat)
    monkeypatch.setattr(grp, "fetch_chats", lambda: state["chats"])
    monkeypatch.setattr(grp, "unlink_chat", lambda chat_id: state["unlinked"].append(chat_id))
    monkeypatch.setattr(grp, "_is_admin", is_admin)
    return state


async def test_start_with_a_code_in_a_group_links_it_and_confirms(api):
    m = await feed(message("/start KOD123"))
    assert api["linked"] == [("KOD123", GROUP, "7-sinf")]
    assert "Ustoz &lt;A&gt;" in m.text and "20:00" in m.text            # teacher name is escaped


async def test_start_with_a_code_via_the_bot_mention_works(api):
    await feed(message("/start@gennis_parent_bot KOD123"))
    assert api["linked"] == [("KOD123", GROUP, "7-sinf")]


async def test_a_bad_taken_or_unreachable_code_says_why():
    assert "eskirgan" in (await feed(message("/start bad"))).text
    assert "boshqa o'qituvchiga" in (await feed(message("/start taken"))).text
    assert "vaqtincha" in (await feed(message("/start down"))).text


async def test_start_with_a_code_in_a_private_chat_links_nothing(api):
    await feed(message("/start KOD123", user=ADMIN, chat=ADMIN, chat_type="private"))
    assert api["linked"] == []


async def test_start_without_a_code_shows_the_intro_without_qosh():
    for cmd in ("/start", "/help", "/yordam"):
        m = await feed(message(cmd, user=MEMBER))
        assert "/qosh" not in m.text and "Telegram bot" in m.text


async def test_qosh_and_ochir_do_nothing_any_more():
    for text in ("/qosh Ali", "/ochir", "/qosh@gennis_parent_bot Ali"):
        assert await feed(message(text)) is None
    cb = {"callback_query": {"id": "c", "chat_instance": "ci", "data": "gadd:11",
                             "from": {"id": ADMIN, "is_bot": False, "first_name": "U"},
                             "message": {"message_id": 9, "date": 1700000000, "text": "x",
                                         "chat": {"id": GROUP, "type": "supergroup", "title": "7-sinf"}}}}
    assert await feed(cb) is None


async def test_royxat_shows_the_platform_selection_for_this_chat(api):
    api["chats"] = [{"chat_id": GROUP, "title": "7-A", "students": [{"id": 1, "name": "Ali Valiyev"}, {"id": 2, "name": "Bobur"}]},
                    {"chat_id": -999, "title": "Boshqa", "students": [{"id": 3, "name": "Begona"}]}]
    m = await feed(message("/royxat", user=MEMBER))
    assert "Ali Valiyev" in m.text and "Bobur" in m.text and "Begona" not in m.text and "2" in m.text


async def test_royxat_for_a_chat_without_a_selection_or_link_or_platform(api, monkeypatch):
    api["chats"] = [{"chat_id": GROUP, "title": "7-A", "students": []}]
    assert "tanlanmagan" in (await feed(message("/royxat", user=MEMBER))).text
    api["chats"] = []
    assert "ulanmagan" in (await feed(message("/royxat", user=MEMBER))).text
    monkeypatch.setattr(grp, "fetch_chats", lambda: None)
    assert "vaqtincha" in (await feed(message("/royxat", user=MEMBER))).text


async def test_removing_the_bot_unlinks_the_chat(api):
    assert await feed(member_update("member", "kicked")) is None
    await feed(member_update("member", "left"))
    assert api["unlinked"] == [GROUP, GROUP]


async def test_the_bot_being_added_to_a_group_introduces_itself(api):
    m = await feed(member_update("left", "member"))
    assert m.chat_id == GROUP and "Telegram bot" in m.text and api["unlinked"] == []


async def test_til_switches_the_group_language_for_admins_only():
    assert "faqat guruh adminlari" in (await feed(message("/til", user=MEMBER))).text.lower()
    assert "Русский" in (await feed(message("/til"))).text
    assert "O'zbek" in (await feed(message("/til"))).text


async def test_a_command_addressed_to_another_bot_is_ignored_but_ours_works(api):
    assert await feed(message("/start@other_bot KOD123")) is None
    assert api["linked"] == []
    await feed(message("/start@gennis_parent_bot KOD123"))
    assert len(api["linked"]) == 1


async def test_an_anonymous_admin_is_an_admin():
    m = await feed(message("/til", user=1087968824, sender_chat=GROUP))
    assert "Русский" in m.text


async def test_private_menu_buttons_do_nothing_in_a_group():
    assert await feed(message("🔍 Farzandimni qidirish", user=MEMBER)) is None


async def test_the_private_flow_still_works():
    m = await feed(message("/start", user=ADMIN, chat=ADMIN, chat_type="private"))
    assert m is not None and "/royxat" not in m.text


def test_is_group_admin_reads_the_chat_member_status(monkeypatch):
    class R:
        def __init__(self, status): self.status = status
        def raise_for_status(self): pass
        def json(self): return {"ok": True, "result": {"status": self.status}}
    for status, expected in (("creator", True), ("administrator", True), ("member", False), ("left", False)):
        monkeypatch.setattr(grp.requests, "post", lambda *a, _s=status, **k: R(_s))
        assert grp.is_group_admin(GROUP, 5) is expected
