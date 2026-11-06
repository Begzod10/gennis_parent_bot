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
