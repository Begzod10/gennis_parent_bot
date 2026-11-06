"""Deactivate the group links made with the retired `/qosh` command.

Groups are now linked from the platform (teacher: "Telegram bot" page), which owns the list of students; the
old links live in `parent_subscriptions` under a negative chat id. They would never be reported again, so this
marks them inactive (rows stay for the record).

    python scripts/deactivate_legacy_group_links.py           # dry-run: counts what would change
    python scripts/deactivate_legacy_group_links.py --apply   # does it
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal  # noqa: E402
from app.models import ParentSubscription  # noqa: E402


def main(apply: bool) -> int:
    """Returns how many active group rows there are (and, with apply, were deactivated)."""
    with SessionLocal() as db:
        rows = db.query(ParentSubscription).filter(
            ParentSubscription.telegram_id < 0, ParentSubscription.is_active.is_(True)).all()
        for r in rows:
            print(f"  {'deactivate' if apply else 'would deactivate'}  chat {r.telegram_id}  student {r.student_platform_id} ({r.student_name})")
            if apply:
                r.is_active = False
        if apply:
            db.commit()
        return len(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true", help="Actually write to the DB.")
    n = main(p.parse_args().apply)
    print(f"{n} row(s) {'deactivated' if '--apply' in sys.argv else 'would be deactivated (dry-run, re-run with --apply)'}")
