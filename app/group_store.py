"""Students linked to a Telegram group.

A group is just another subscriber: ParentSubscription.telegram_id holds the (negative) chat id, so the
existing report tasks reach it without a schema change. Only the group's own rows are ever touched here.
"""
from typing import Optional

from app.db import SessionLocal
from app.models import ParentSubscription


def is_group_chat_id(chat_id: int) -> bool:
    return chat_id < 0


def link_student(chat_id: int, chat_title: Optional[str], student_id: int, student_name: str) -> bool:
    """Link a student to the group. False when it is already linked (and active)."""
    with SessionLocal() as db:
        exists = db.query(ParentSubscription).filter_by(
            telegram_id=chat_id, student_platform_id=student_id, is_active=True).first()
        if exists:
            return False
        db.add(ParentSubscription(telegram_id=chat_id, parent_name=(chat_title or "")[:100],
                                  student_platform_id=student_id, student_name=student_name[:100]))
        db.commit()
        return True


def list_links(chat_id: int) -> list[dict]:
    with SessionLocal() as db:
        rows = db.query(ParentSubscription).filter_by(telegram_id=chat_id, is_active=True) \
            .order_by(ParentSubscription.student_name).all()
        return [{"sub_id": r.id, "student_id": r.student_platform_id, "name": r.student_name} for r in rows]


def unlink(chat_id: int, sub_id: int) -> Optional[str]:
    """Deactivate one link of THIS group; returns the student's name, or None if it is not this group's."""
    with SessionLocal() as db:
        row = db.query(ParentSubscription).filter_by(id=sub_id, telegram_id=chat_id, is_active=True).first()
        if row is None:
            return None
        row.is_active = False
        name = row.student_name
        db.commit()
        return name
