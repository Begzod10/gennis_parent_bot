from app.group_report import format_group_daily, split_messages

STATS = {"name": "Ali Valiyev", "total_points": 1200, "global_rank": 7, "weekly_lessons": 5,
         "weekly_points": 90, "weekly_rank": 3, "weekly_exercises": {"correct": 8, "total": 10}}


def test_one_message_names_every_student_with_their_numbers():
    texts = format_group_daily("uz", [STATS, {**STATS, "name": "Bobur"}], "06.11.2026")
    assert len(texts) == 1
    t = texts[0]
    assert "Ali Valiyev" in t and "Bobur" in t and "06.11.2026" in t
    assert "1200" in t and "#7" in t and "8/10" in t and "90" in t


def test_a_student_whose_stats_failed_is_still_listed():
    texts = format_group_daily("uz", [STATS, None], "06.11.2026", missing_names=["Vali"])
    assert "Vali" in texts[0] and "Ali Valiyev" in texts[0]


def test_russian_wording():
    assert "Ежедневный отчёт" in format_group_daily("ru", [STATS], "06.11.2026")[0]


def test_html_in_names_is_escaped():
    t = format_group_daily("uz", [{**STATS, "name": "<b>x</b> & y"}], "d")[0]
    assert "<b>x</b>" not in t and "&lt;b&gt;x&lt;/b&gt; &amp; y" in t


def test_a_long_class_is_split_at_student_boundaries_under_the_telegram_limit():
    many = [{**STATS, "name": f"Oquvchi {i}"} for i in range(60)]
    texts = format_group_daily("uz", many, "d")
    assert len(texts) > 1 and all(len(t) <= 4096 for t in texts)
    joined = "".join(texts)
    assert all(f"Oquvchi {i}<" in joined or f"Oquvchi {i}</b>" in joined for i in range(60))


def test_split_messages_never_breaks_a_block():
    parts = split_messages("H\n", ["a" * 10 + "\n", "b" * 10 + "\n", "c" * 10 + "\n"], limit=25)
    assert parts == ["H\n" + "a" * 10 + "\n" + "b" * 10 + "\n", "c" * 10 + "\n"]


def _course(title, done, total):
    return {"title": title, "lessons_completed": done, "lessons_total": total}


COURSES = [_course("Python asoslari", 10, 10), _course("Web dasturlash", 7, 12), _course("SQL", 2, 10)]


def test_report_shows_finished_courses_and_those_in_progress():
    t = format_group_daily("uz", [{**STATS, "courses": COURSES}], "d")[0]
    assert "1/3" in t
    assert "✅ Python asoslari" in t
    assert "Web dasturlash — 7/12" in t and "58%" in t
    assert "SQL — 2/10" in t and "20%" in t


def test_a_course_without_lessons_is_not_counted():
    t = format_group_daily("uz", [{**STATS, "courses": [_course("Bo'sh", 0, 0), _course("A", 3, 3)]}], "d")[0]
    assert "1/1" in t and "Bo'sh" not in t


def test_a_student_without_courses_says_so():
    t = format_group_daily("uz", [{**STATS, "courses": []}], "d")[0]
    assert "🎓" in t and "0/0" not in t
    assert "courses" not in t


def test_stats_without_a_courses_key_still_render():
    t = format_group_daily("uz", [STATS], "d")[0]
    assert "Ali Valiyev" in t and "🎓" in t


def test_course_titles_are_escaped():
    t = format_group_daily("uz", [{**STATS, "courses": [_course("<i>x</i>", 1, 5)]}], "d")[0]
    assert "<i>x</i>" not in t and "&lt;i&gt;x&lt;/i&gt;" in t


def test_many_courses_are_capped_with_a_remainder_note():
    courses = [_course(f"Kurs {i}", 1, 5) for i in range(9)]
    t = format_group_daily("uz", [{**STATS, "courses": courses}], "d")[0]
    assert "0/9" in t and t.count("Kurs ") <= 5 and "+4" in t


def test_russian_course_wording():
    t = format_group_daily("ru", [{**STATS, "courses": COURSES}], "d")[0]
    assert "Курсы" in t and "1/3" in t and "Web dasturlash — 7/12" in t
