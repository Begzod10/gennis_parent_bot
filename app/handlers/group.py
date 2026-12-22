"""Telegram group chats. A group is linked from the platform (teacher: "Telegram bot" -> "Add group"): the
t.me/<bot>?startgroup=<code> link makes Telegram send `/start <code>` here once the bot is added, and the bot
hands the code to the platform. Which students a group reports on is chosen on the platform, not here.

The webhook answers every update with its FIRST bot call (see main.InlineSession), so each handler does
exactly one reply and nothing here may depend on a bot call's return value. The one thing that needs a real
round trip, "is this user a group admin?" (for /til), goes through a plain HTTPS call (is_group_admin).
"""
import asyncio
import logging
from html import escape
from typing import Optional

import requests
from aiogram import Router, F, types
from aiogram.filters import Command, CommandObject

from app.config import BOT_TOKEN, BOT_USERNAME
from app.handlers.start import get_lang, set_lang
from app.i18n import t
from app.tech_api import LinkError, link_chat, fetch_chats, unlink_chat

logger = logging.getLogger(__name__)

_GROUP_TYPES = {"group", "supergroup"}
_ADMIN_STATUSES = {"creator", "administrator"}

router = Router()


def _addressed_to_me(message: types.Message) -> bool:
    """`/cmd@other_bot ...` belongs to another bot in the same group."""
    first = (message.text or "").split(maxsplit=1)[0] if message.text else ""
    if "@" in first:
        return first.split("@", 1)[1].lower() == BOT_USERNAME.lower()
    return True


router.message.filter(F.chat.type.in_(_GROUP_TYPES), _addressed_to_me)
router.my_chat_member.filter(F.chat.type.in_(_GROUP_TYPES))


# ── admin check (only /til needs it) ──────────────────────────────────────────

def is_group_admin(chat_id: int, user_id: int) -> bool:
    resp = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/getChatMember",
        json={"chat_id": chat_id, "user_id": user_id}, timeout=8,
    )
    resp.raise_for_status()
    return resp.json()["result"]["status"] in _ADMIN_STATUSES


async def _is_admin(chat_id: int, user_id: int) -> bool:
    return await asyncio.to_thread(is_group_admin, chat_id, user_id)


async def _admin_gate(chat_id: int, user_id: int, sender_chat_id: Optional[int] = None) -> Optional[bool]:
    """True/False, or None when Telegram could not be asked. A message sent as the group itself comes from
    an anonymous admin, who is by definition an admin."""
    if sender_chat_id is not None and sender_chat_id == chat_id:
        return True
    try:
        return await _is_admin(chat_id, user_id)
    except Exception as e:  # noqa: BLE001 — never log the exception text: it can carry the request URL
        logger.warning("admin check failed chat=%s user=%s: %s", chat_id, user_id, type(e).__name__)
        return None


# ── /start <code>, help ───────────────────────────────────────────────────────

@router.message(Command("start", "help", "yordam", ignore_mention=True))
async def cmd_start(message: types.Message, command: CommandObject) -> None:
    lang = get_lang(message.chat.id)
    args = (command.args or "").split() if command.command == "start" else []
    if not args:
        await message.reply(t(lang, "grp_intro"))
        return
    try:
        result = await asyncio.to_thread(link_chat, args[0], message.chat.id, message.chat.title)
    except LinkError as e:
        key = {"invalid": "grp_link_invalid", "taken": "grp_link_taken"}.get(e.reason, "grp_unavailable")
        await message.reply(t(lang, key))
        return
    await message.reply(t(lang, "grp_linked", teacher=escape(result.get("teacher_name") or "")))


@router.my_chat_member()
async def bot_membership_changed(event: types.ChatMemberUpdated) -> None:
    new_status = event.new_chat_member.status
    if new_status in ("left", "kicked"):
        await asyncio.to_thread(unlink_chat, event.chat.id)
        return
    if new_status in ("member", "administrator") and event.old_chat_member.status in ("left", "kicked"):
        await event.answer(t(get_lang(event.chat.id), "grp_intro"))


# ── /royxat, /til ─────────────────────────────────────────────────────────────

@router.message(Command("royxat", ignore_mention=True))
async def cmd_list(message: types.Message) -> None:
    lang = get_lang(message.chat.id)
    chats = await asyncio.to_thread(fetch_chats)
    if chats is None:
        await message.reply(t(lang, "grp_unavailable"))
        return
    chat = next((c for c in chats if c["chat_id"] == message.chat.id), None)
    if chat is None:
        await message.reply(t(lang, "grp_not_linked"))
        return
    if not chat["students"]:
        await message.reply(t(lang, "grp_list_empty"))
        return
    lines = "".join(f"{i}. {escape(s['name'])}\n" for i, s in enumerate(chat["students"], 1))
    await message.reply(t(lang, "grp_list_title", title=escape(chat.get("title") or ""), n=len(chat["students"])) + lines)


@router.message(Command("til", ignore_mention=True))
async def cmd_language(message: types.Message) -> None:
    lang = get_lang(message.chat.id)
    ok = await _admin_gate(message.chat.id, message.from_user.id,
                           message.sender_chat.id if message.sender_chat else None)
    if not ok:
        await message.reply(t(lang, "grp_admin_check_failed" if ok is None else "grp_admin_only"))
        return
    new_lang = "ru" if lang == "uz" else "uz"
    set_lang(message.chat.id, new_lang)
    await message.reply(t(new_lang, "grp_lang_set"))
