"""One-off cleanup: deactivate the links made with the retired /qosh command (negative chat ids)."""
from app.models import ParentSubscription
from scripts import deactivate_legacy_group_links as cleanup


def _rows(db):
    return [ParentSubscription(telegram_id=-100, parent_name="g", student_platform_id=1, student_name="A"),
            ParentSubscription(telegram_id=-200, parent_name="g", student_platform_id=2, student_name="B"),
            ParentSubscription(telegram_id=-300, parent_name="g", student_platform_id=3, student_name="C", is_active=False),
            ParentSubscription(telegram_id=555, parent_name="P", student_platform_id=1, student_name="A")]


def _active(db):
    db.expire_all()
    return sorted(r.telegram_id for r in db.query(ParentSubscription).filter_by(is_active=True).all())


def test_dry_run_changes_nothing_and_counts_the_group_rows(db):
    db.add_all(_rows(db)); db.commit()
    assert cleanup.main(apply=False) == 2
    assert _active(db) == [-200, -100, 555]


def test_apply_deactivates_only_active_group_rows(db):
    db.add_all(_rows(db)); db.commit()
    assert cleanup.main(apply=True) == 2
    assert _active(db) == [555]
    assert cleanup.main(apply=True) == 0                      # idempotent
