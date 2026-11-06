from app import group_store as gs
from app.models import ParentSubscription

CHAT = -1001234567890


def test_a_student_is_linked_once_per_group():
    assert gs.link_student(CHAT, "7-sinf", 11, "Ali") is True
    assert gs.link_student(CHAT, "7-sinf", 11, "Ali") is False            # duplicate
    assert gs.link_student(-1009999, "boshqa", 11, "Ali") is True          # another group may link the same student
    assert [r["name"] for r in gs.list_links(CHAT)] == ["Ali"]


def test_unlinking_deactivates_and_only_inside_the_own_group():
    gs.link_student(CHAT, "7-sinf", 11, "Ali")
    sub_id = gs.list_links(CHAT)[0]["sub_id"]
    assert gs.unlink(-1009999, sub_id) is None                              # someone else's group: refused
    assert gs.unlink(CHAT, sub_id) == "Ali"
    assert gs.list_links(CHAT) == []


def test_a_removed_student_can_be_linked_again():
    gs.link_student(CHAT, "g", 11, "Ali")
    gs.unlink(CHAT, gs.list_links(CHAT)[0]["sub_id"])
    assert gs.link_student(CHAT, "g", 11, "Ali") is True
    assert len(gs.list_links(CHAT)) == 1


def test_group_ids_are_negative():
    assert gs.is_group_chat_id(CHAT) and not gs.is_group_chat_id(555)


def test_the_group_row_stores_the_group_title_as_parent_name(db):
    gs.link_student(CHAT, "7-sinf", 11, "Ali")
    assert db.query(ParentSubscription).one().parent_name == "7-sinf"
