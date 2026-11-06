"""Telegram group chats: admins link students one by one; the bot then posts the daily report there.

The webhook answers every update with its FIRST bot call (see main.InlineSession), so each handler does
exactly one reply and nothing here may depend on a bot call's return value. The one thing that needs a real
round trip, "is this user a group admin?", goes through a plain HTTPS call (is_group_admin).
"""
import asyncio
import logging
from html import escape
from typing import Optional

import requests
from aiogram import Router, F, types
from aiogram.filters import Command, CommandObject
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app import group_store
from app.config import BOT_TOKEN, BOT_USERNAME
from app.handlers.start import get_lang, set_lang
from app.i18n import t
from app.tech_api import search_students, fetch_stats

logger = logging.getLogger(__name__)

_GROUP_TYPES = {"group", "supergroup"}
_MAX_RESULTS = 8
_ADMIN_STATUSES = {"creator", "administrator"}

router = Router()


def _addressed_to_me(message: types.Message) -> bool:
    """`/qosh@other_bot ...` belongs to another bot in the same group."""
    first = (message.text or "").split(maxsplit=1)[0] if message.text else ""
    if "@" in first:
        return first.split("@", 1)[1].lower() == BOT_USERNAME.lower()
    return True


router.message.filter(F.chat.type.in_(_GROUP_TYPES), _addressed_to_me)
router.callback_query.filter(F.message.chat.type.in_(_GROUP_TYPES))
router.my_chat_member.filter(F.chat.type.in_(_GROUP_TYPES))


# ── admin check ───────────────────────────────────────────────────────────────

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
    except Exception as e:  # noqa: BLE001
        logger.warning("admin check failed chat=%s user=%s: %s", chat_id, user_id, e)
        return None


def _gate_text(lang: str, ok: Optional[bool]) -> str:
    return t(lang, "grp_admin_check_failed" if ok is None else "grp_admin_only")


# ── help / intro ──────────────────────────────────────────────────────────────

@router.message(Command("start", "help", "yordam", ignore_mention=True))
async def cmd_help(message: types.Message) -> None:
    await message.reply(t(get_lang(message.chat.id), "grp_intro"))


@router.my_chat_member()
async def bot_membership_changed(event: types.ChatMemberUpdated) -> None:
    joined = event.new_chat_member.status in ("member", "administrator")
    was_out = event.old_chat_member.status in ("left", "kicked")
    if joined and was_out:
        await event.answer(t(get_lang(event.chat.id), "grp_intro"))


# ── link a student (one by one) ───────────────────────────────────────────────

@router.message(Command("qosh", ignore_mention=True))
async def cmd_add(message: types.Message, command: CommandObject) -> None:
    lang = get_lang(message.chat.id)
    ok = await _admin_gate(message.chat.id, message.from_user.id,
                           message.sender_chat.id if message.sender_chat else None)
    if not ok:
        await message.reply(_gate_text(lang, ok))
        return
    query = (command.args or "").strip()
    if len(query) < 2:
        await message.reply(t(lang, "grp_add_usage"))
        return
    try:
        students = await asyncio.to_thread(search_students, query)
    except Exception as e:  # noqa: BLE001
        logger.error("group search error: %s", e)
        await message.reply(t(lang, "search_error"))
        return
    if not students:
        await message.reply(t(lang, "not_found", q=escape(query)))
        return
    shown = students[:_MAX_RESULTS]
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=s["name"], callback_data=f"gadd:{s['id']}")] for s in shown
    ])
    await message.reply(t(lang, "grp_found", n=len(shown)), reply_markup=keyboard)


@router.callback_query(F.data.startswith("gadd:"))
async def cb_add(callback: types.CallbackQuery) -> None:
    chat = callback.message.chat
    lang = get_lang(chat.id)
    ok = await _admin_gate(chat.id, callback.from_user.id)
    if not ok:
        await callback.answer(_gate_text(lang, ok), show_alert=True)
        return
    try:
        student_id = int(callback.data.split(":", 1)[1])
    except ValueError:
        await callback.answer(t(lang, "stats_error"), show_alert=True)
        return
    stats = await asyncio.to_thread(fetch_stats, student_id)
    if not stats or not stats.get("name"):
        await callback.answer(t(lang, "stats_error"), show_alert=True)
        return
    name = stats["name"]
    created = group_store.link_student(chat.id, chat.title, student_id, name)
    await callback.message.edit_text(t(lang, "grp_linked" if created else "grp_already", name=escape(name)))


# ── list / remove / language ──────────────────────────────────────────────────

@router.message(Command("royxat", ignore_mention=True))
async def cmd_list(message: types.Message) -> None:
    lang = get_lang(message.chat.id)
    links = group_store.list_links(message.chat.id)
    if not links:
        await message.reply(t(lang, "grp_list_empty"))
        return
    lines = "".join(f"{i}. {escape(r['name'])}\n" for i, r in enumerate(links, 1))
    await message.reply(t(lang, "grp_list_title", n=len(links)) + lines)


@router.message(Command("ochir", ignore_mention=True))
async def cmd_remove(message: types.Message) -> None:
    lang = get_lang(message.chat.id)
    ok = await _admin_gate(message.chat.id, message.from_user.id,
                           message.sender_chat.id if message.sender_chat else None)
    if not ok:
        await message.reply(_gate_text(lang, ok))
        return
    links = group_store.list_links(message.chat.id)
    if not links:
        await message.reply(t(lang, "grp_list_empty"))
        return
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=r["name"], callback_data=f"gdel:{r['sub_id']}")] for r in links
    ])
    await message.reply(t(lang, "grp_ask_remove"), reply_markup=keyboard)


@router.callback_query(F.data.startswith("gdel:"))
async def cb_remove(callback: types.CallbackQuery) -> None:
    chat = callback.message.chat
    lang = get_lang(chat.id)
    ok = await _admin_gate(chat.id, callback.from_user.id)
    if not ok:
        await callback.answer(_gate_text(lang, ok), show_alert=True)
        return
    try:
        sub_id = int(callback.data.split(":", 1)[1])
    except ValueError:
        await callback.answer(t(lang, "stats_error"), show_alert=True)
        return
    name = group_store.unlink(chat.id, sub_id)
    if name is None:
        await callback.answer(t(lang, "grp_list_empty"), show_alert=True)
        return
    await callback.message.edit_text(t(lang, "grp_removed", name=escape(name)))


@router.message(Command("til", ignore_mention=True))
async def cmd_language(message: types.Message) -> None:
    lang = get_lang(message.chat.id)
    ok = await _admin_gate(message.chat.id, message.from_user.id,
                           message.sender_chat.id if message.sender_chat else None)
    if not ok:
        await message.reply(_gate_text(lang, ok))
        return
    new_lang = "ru" if lang == "uz" else "uz"
    set_lang(message.chat.id, new_lang)
    await message.reply(t(new_lang, "grp_lang_set"))
