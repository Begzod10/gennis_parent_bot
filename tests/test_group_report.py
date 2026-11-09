from app.group_report import format_group_daily, split_messages


def S(name, total=0, courses=None, sub=0, gp=0, ex=(0, 0, 0)):
    """A student-stats payload as /bot/student-stats returns it (only the fields the group report reads)."""
    return {"name": name, "total_points": total, "courses": courses or [],
            "daily_projects": {"submitted": sub, "points": gp},
            "daily_exercises": {"correct": ex[0], "total": ex[1], "points": ex[2]}}


def C(title, done, total):
    return {"title": title, "lessons_completed": done, "lessons_total": total}


def text(lang, stats, missing=None):
    return "".join(format_group_daily(lang, stats, "09.11.2026", missing))


def section(t, heading_marker):
    """The lines of one section: from its heading line up to the next blank line."""
    lines = t.split("\n")
    i = next(k for k, ln in enumerate(lines) if heading_marker in ln)
    out = [lines[i]]
    for ln in lines[i + 1:]:
        if not ln.strip():
            break
        out.append(ln)
    return out


def names_in_order(lines):
    import re
    return [m.group(1) for ln in lines[1:] if (m := re.search(r"<b>(.*?)</b>", ln))]


def test_three_sections_in_order_projects_exercises_total():
    t = text("uz", [S("Ali", total=100, sub=1, gp=50, ex=(2, 3, 20))])
    assert t.index("📁") < t.index("✏️") < t.index("🏆")
    assert "09.11.2026" in t


def test_projects_are_ranked_by_points_graded_today_then_by_number_submitted():
    t = text("uz", [S("Past", sub=1, gp=10), S("Eng", sub=1, gp=90), S("Ikki", sub=2, gp=90)])
    assert names_in_order(section(t, "📁")) == ["Ikki", "Eng", "Past"]
    assert "+90 ball" in t


def test_a_project_submitted_but_not_graded_yet_says_so_and_ranks_below_graded_ones():
    t = text("uz", [S("Baholangan", sub=1, gp=40), S("Kutmoqda", sub=1, gp=0)])
    lines = section(t, "📁")
    assert names_in_order(lines) == ["Baholangan", "Kutmoqda"]
    assert "baholanmagan" in lines[-1]


def test_points_graded_today_for_an_older_submission_still_count():
    t = text("uz", [S("Eski", sub=0, gp=70)])
    assert "Eski" in section(t, "📁")[1] and "+70" in section(t, "📁")[1]


def test_exercises_are_ranked_by_points_awarded_then_correct_answers():
    t = text("uz", [S("A", ex=(5, 5, 30)), S("B", ex=(9, 12, 90)), S("C", ex=(8, 8, 30))])
    assert names_in_order(section(t, "✏️")) == ["B", "C", "A"]
    assert "9/12" in t and "+90 ball" in t


def test_total_ranking_lists_everyone_highest_first_with_finished_courses():
    t = text("uz", [S("Past", total=100), S("Yuqori", total=900, courses=[C("Py", 10, 10), C("Web", 3, 9)])])
    lines = section(t, "🏆")
    assert names_in_order(lines) == ["Yuqori", "Past"]
    assert "900" in lines[1]
    assert any("🎓" in ln and "1/2" in ln for ln in lines)


def test_a_section_nobody_qualifies_for_is_hidden():
    t = text("uz", [S("Ali", total=10), S("Vali", total=20)])
    assert "📁" not in t and "✏️" not in t and "🏆" in t


def test_students_with_no_activity_today_appear_only_in_the_total_ranking():
    t = text("uz", [S("Faol", total=5, sub=1, gp=10), S("Jim", total=500)])
    assert "Jim" not in "\n".join(section(t, "📁"))
    assert "Jim" in "\n".join(section(t, "🏆"))


def test_a_student_whose_stats_failed_is_still_listed():
    t = text("uz", [S("Ali", total=1)], missing=["Vali"])
    assert "Vali" in t and "Ali" in t


def test_course_less_student_gets_no_course_line_noise():
    t = text("uz", [S("Ali", total=1, courses=[])])
    assert "0/0" not in t


def test_a_course_without_lessons_is_not_counted():
    t = text("uz", [S("Ali", total=1, courses=[C("Bo'sh", 0, 0), C("A", 3, 3)])])
    assert "1/1" in t


def test_html_in_names_is_escaped():
    t = text("uz", [S("<b>x</b> & y", total=1)])
    assert "&lt;b&gt;x&lt;/b&gt; &amp; y" in t


def test_russian_wording():
    t = text("ru", [S("Ali", total=1, sub=1, gp=5, ex=(1, 1, 5))])
    assert "Ежедневный отчёт" in t and "проект" in t.lower() and "упражн" in t.lower() and "общ" in t.lower()


def test_a_long_class_is_split_at_row_boundaries_under_the_telegram_limit():
    many = [S(f"Oquvchi {i}", total=i, sub=1, gp=i + 1, ex=(1, 1, i + 1)) for i in range(80)]
    texts = format_group_daily("uz", many, "d")
    assert len(texts) > 1 and all(len(t) <= 4096 for t in texts)
    joined = "".join(texts)
    assert all(f"Oquvchi {i}</b>" in joined for i in range(80))


def test_split_messages_never_breaks_a_block():
    parts = split_messages("H\n", ["a" * 10 + "\n", "b" * 10 + "\n", "c" * 10 + "\n"], limit=25)
    assert parts == ["H\n" + "a" * 10 + "\n" + "b" * 10 + "\n", "c" * 10 + "\n"]
