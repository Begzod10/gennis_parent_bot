"""Daily group report: a one-line, rule-based comment under every student who worked today, and one block at the
end naming who did not (with how long since they were last on the platform). Every field the comments read is
optional, so a platform that has not deployed them yet gives the old report, not a crash."""
from app.group_report import format_group_daily

DATE = "22.12.2026"


def S(name, total=0, ex=(0, 0, 0), sub=0, gp=0, **extra):
    d = {"name": name, "total_points": total, "courses": [],
         "daily_exercises": {"correct": ex[0], "total": ex[1], "points": ex[2]},
         "daily_projects": {"submitted": sub, "points": gp}}
    for k, v in extra.items():
        if k in ("approved", "rejected", "pending", "grades"):
            d["daily_projects"][k] = v
        else:
            d[k] = v
    return d


def text(lang, stats):
    return "".join(format_group_daily(lang, stats, DATE))


def comment_of(t, name):
    """The 💬 line right under the student's row in the total ranking."""
    lines = t.split("\n")
    i = max(k for k, ln in enumerate(lines) if f"<b>{name}</b>" in ln and ("ball" in ln or "балл" in ln))
    nxt = lines[i + 1]
    return nxt if "💬" in nxt else None


def test_exercise_accuracy_good_average_and_needs_review():
    t = text("uz", [S("A", ex=(9, 10, 90)), S("B", ex=(6, 10, 60)), S("C", ex=(4, 10, 40))])
    assert "🟢" in comment_of(t, "A") and "90%" in comment_of(t, "A") and "yaxshi" in comment_of(t, "A")
    assert "🟡" in comment_of(t, "B") and "60%" in comment_of(t, "B") and "o'rtacha" in comment_of(t, "B")
    assert "🔴" in comment_of(t, "C") and "takrorlash" in comment_of(t, "C")


def test_the_80_and_50_percent_borders():
    t = text("uz", [S("A", ex=(8, 10, 1)), S("B", ex=(5, 10, 1)), S("C", ex=(49, 100, 1))])
    assert "🟢" in comment_of(t, "A") and "🟡" in comment_of(t, "B") and "🔴" in comment_of(t, "C")


def test_projects_approved_with_grades_returned_and_waiting():
    t = text("uz", [S("Ikrom", ex=(29, 46, 90), sub=3, approved=3, rejected=1, pending=1, grades=["A", "B", "B"])])
    c = comment_of(t, "Ikrom")
    assert "63%" in c and "3 loyiha qabul (A, B, B)" in c and "1 loyiha qaytarildi" in c and "1 loyiha tekshiruvda" in c


def test_points_from_elsewhere_still_count_as_activity():
    t = text("uz", [S("Oyinchi", daily_points=40, last_active_at="2026-12-22T10:00:00+00:00")])
    assert "+40" in comment_of(t, "Oyinchi")
    assert "faol emas" not in t


def test_idle_students_are_listed_once_at_the_end_with_days_since_last_seen():
    t = text("uz", [
        S("Faol", ex=(1, 1, 5)),
        S("Kirdi", last_active_at="2026-12-22T14:01:00+00:00"),       # 19:01 Tashkent today
        S("Kecha", last_active_at="2026-12-21T11:36:00+00:00"),
        S("Tort", last_active_at="2026-12-18T10:07:00+00:00"),
        S("Late", last_active_at="2026-12-21T20:30:00+00:00"),        # 01:30 Tashkent on the 22nd -> today
        S("Hech"),
    ])
    idle = t[t.index("💤"):]
    assert "(5)" in idle.split("\n")[0]
    assert "Kirdi</b> — kirdi, ish qilmadi" in idle
    assert "Kecha</b> — kecha kirgan" in idle
    assert "Tort</b> — 4 kundan beri kirmadi" in idle
    assert "Late</b> — kirdi, ish qilmadi" in idle
    assert "<b>Hech</b>\n" in idle
    assert "Faol" not in idle
    assert comment_of(t, "Tort") is None          # idle students get no 💬 line in the ranking


def test_an_old_platform_payload_still_works_and_shows_accuracy():
    t = text("uz", [S("Ali", total=5, ex=(9, 10, 50)), S("Vali", total=3)])
    assert "🟢" in comment_of(t, "Ali")
    assert "Vali" in t[t.index("💤"):]


def test_russian_comments():
    t = text("ru", [S("A", ex=(4, 10, 1), sub=1, approved=1, grades=["A"]),
                    S("B", last_active_at="2026-12-19T10:00:00+00:00")])
    assert "нужно повторить" in comment_of(t, "A").lower() or "повтор" in comment_of(t, "A")
    assert "принят" in comment_of(t, "A")
    assert "Сегодня неактивны" in t and "3 дн" in t


def test_a_40_student_class_stays_under_the_telegram_limit():
    many = [S(f"O'quvchi {i}", total=1000 - i, ex=(i % 10, 10, 5), sub=1, approved=1, grades=["A"])
            for i in range(20)]
    many += [S(f"Jim {i}", total=10, last_active_at="2026-12-15T10:00:00+00:00") for i in range(20)]
    texts = format_group_daily("uz", many, DATE)
    assert len(texts) <= 2 and all(len(x) <= 4096 for x in texts)
