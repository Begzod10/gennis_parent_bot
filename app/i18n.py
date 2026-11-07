TEXTS = {
    "uz": {
        # ── group chats ──
        "grp_intro": (
            "👋 Salom! Men <b>Gennis Parent Bot</b>man.\n\n"
            "Bu guruhni platformadagi o'qituvchi ulaydi: platformada <b>«Telegram bot»</b> bo'limida "
            "«Guruh qo'shish» ni bosing va havola orqali meni shu guruhga qo'shing. Qaysi o'quvchilarning "
            "natijasi yuborilishini ham o'sha yerda tanlaysiz. Natijalar har kuni soat <b>20:00</b> da "
            "bitta umumiy xabar bo'lib keladi.\n\n"
            "/royxat — bu guruhga ulangan o'quvchilar\n"
            "/til — guruh tilini o'zgartirish (faqat adminlar)"
        ),
        "grp_admin_only": "🔒 Bu buyruq faqat guruh adminlari uchun.",
        "grp_admin_check_failed": "⚠️ Admin ekanligingizni tekshirib bo'lmadi. Keyinroq urinib ko'ring.",
        "grp_linked": (
            "✅ Guruh <b>{teacher}</b> uchun ulandi.\n"
            "O'quvchilarni platformada «Telegram bot» bo'limida tanlang. Natijalar har kuni 20:00 da shu yerga keladi."
        ),
        "grp_link_invalid": "⚠️ Havola eskirgan yoki allaqachon ishlatilgan. Platformada «Guruh qo'shish» orqali yangisini oling.",
        "grp_link_taken": "⚠️ Bu guruh boshqa o'qituvchiga ulangan.",
        "grp_unavailable": "⚠️ Platforma vaqtincha javob bermayapti. Keyinroq urinib ko'ring.",
        "grp_not_linked": "📭 Bu guruh hali platformadan ulanmagan.\nPlatformada «Telegram bot» bo'limida «Guruh qo'shish» ni bosing.",
        "grp_list_title": "📋 <b>{title}</b>: {n} ta o'quvchi\n",
        "grp_list_empty": "📭 Hech qaysi o'quvchi tanlanmagan.\nPlatformada «Telegram bot» bo'limida tanlang.",
        "grp_lang_set": "🌐 Guruh tili: O'zbek",
        "grp_daily_header": "🌙 <b>Kunlik hisobot</b> — {date}\n━━━━━━━━━━━━━━━━━━━\n",
        "grp_student_line": (
            "👤 <b>{name}</b>\n"
            "   🏆 {total} ball (#{rank})  •  📖 {lessons} ta dars  •  ✏️ {correct}/{ex_total} mashq\n"
            "   ⭐ Haftalik: <b>{wpts}</b> ball (#{wrank})\n"
        ),
        "grp_student_missing": "⚠️ <b>{name}</b> — ma'lumot olinmadi\n",
        "grp_courses_head": "   🎓 Kurslar: <b>{done}/{n}</b> tugatgan\n",
        "grp_courses_none": "   🎓 Kurslar: yozilmagan\n",
        "grp_course_done": "   ✅ {title}\n",
        "grp_course_prog": "   📘 {title} — {done}/{total} dars ({pct}%)\n",
        "grp_courses_more": "   … yana +{n} ta kurs\n",
        "welcome": (
            "👋 Salom! <b>Gennis Parent Bot</b>ga xush kelibsiz!\n\n"
            "Bu bot orqali farzandingizning o'qish natijalarini\n"
            "har kuni avtomatik olasiz — hech qanday parol kerak emas.\n\n"
            "👇 Boshlash uchun farzandingizni qidiring:"
        ),
        "btn_search": "🔍 Farzandimni qidirish",
        "btn_my_children": "👨‍👧 Farzandlarim ro'yxati",
        "btn_unsubscribe": "❌ Obunani bekor qilish",
        "btn_language": "🌐 Til: O'zbek",
        "ask_name": "👤 Farzandingizning <b>ism yoki familiyasini</b> kiriting:",
        "search_too_short": "⚠️ Kamida 2 ta harf kiriting.",
        "search_error": "⚠️ Qidirishda xatolik yuz berdi. Keyinroq urinib ko'ring.",
        "not_found": "😔 <b>{q}</b> bo'yicha o'quvchi topilmadi.\nIsm yoki familiyani tekshirib qayta kiriting.",
        "found": "✅ <b>{n}</b> ta o'quvchi topildi.\nFarzandingizni tanlang 👇",
        "already_subscribed": "✅ Siz allaqachon bu o'quvchiga obuna bo'lgansiz!",
        "subscribed": "🎉 <b>{name}</b> uchun kunlik hisobot yoqildi!\n\n📅 Har kuni soat <b>20:00</b> da o'qish natijalari yuboriladi.",
        "cancel": "❌ Qidiruv bekor qilindi.",
        "no_subs": "📭 Siz hali hech qanday o'quvchiga obuna bo'lmagansiz.\n🔍 Farzandingizni qidiring:",
        "my_children_title": "👨‍👧 Sizning farzandlaringiz ({n} ta).\nNatijalarni ko'rish uchun tanlang 👇",
        "stats_error": "⚠️ Ma'lumot olishda xatolik.",
        "no_active_subs": "📭 Faol obunalar yo'q.",
        "ask_unsub": "🗑 Qaysi farzanddan obunani bekor qilmoqchisiz?",
        "unsubbed": "✅ <b>{name}</b> uchun kunlik hisobot bekor qilindi.",
        "main_menu": "🏠 Asosiy menyu:",
        "btn_add_new": "➕ Yangi qo'shish",
        "btn_back": "⬅️ Ortga",
        "btn_cancel": "❌ Bekor qilish",
        "btn_overview": "📊 Umumiy",
        "btn_today": "☀️ Bugun",
        "btn_weekly": "📅 Hafta",
        "btn_monthly": "📆 Oy",
        "daily_header": "🌙 <b>Kunlik hisobot</b>\n━━━━━━━━━━━━━━━━━━━\n",
        "weekly_report_header": "📊 <b>Haftalik hisobot</b> — {name}\n━━━━━━━━━━━━━━━━━━━\n",
        "weekly_report_total": "🏆 Umumiy ball: <b>{total}</b>  |  🥇 <b>#{rank}</b>\n",
        "weekly_report_activity": "📅 <b>Bu hafta:</b>\n   📖 {lessons} ta dars  •  ✏️ {correct}/{total} to'g'ri\n   ⭐ <b>{pts}</b> ball  •  📈 Haftalik: <b>#{wrank}</b> o'rin\n",
        "weekly_report_projects": "🗂 <b>Loyihalar:</b>\n",
        "weekly_report_no_projects": "🗂 Loyihalar yo'q\n",
        "stats_title": "📊 <b>{name}</b> natijalari\n━━━━━━━━━━━━━━━━━━━\n",
        "total_pts": "🏆 Umumiy ball: <b>{v}</b>  |  🥇 Reyting: <b>#{rank}</b>\n",
        "weekly_header": "📅 <b>Bu hafta:</b>\n",
        "weekly_activity": "   📖 {lessons} ta dars  •  ✏️ {correct}/{total} to'g'ri mashq\n",
        "weekly_score": "   ⭐ <b>{pts}</b> ball  •  📈 Haftalik: <b>#{rank}</b> o'rin\n",
        "separator": "━━━━━━━━━━━━━━━━━━━\n",
        "lessons": "   📖 Darslar: {done}/{total}\n",
        "exercises": "   ✏️ Mashqlar: {correct}/{total} to'g'ri\n",
        "no_projects": "",
        "project_line": "   {emoji} Loyiha{grade}{pts}\n",
        "grade_label": " | Baho: {v}",
        "pts_label": " | +{v} ball",
        "today_title": "☀️ <b>Bugungi natijalar</b> — {name}\n━━━━━━━━━━━━━━━━━━━\n",
        "today_pts": "⭐ Bugungi ball: <b>{v}</b>\n",
        "today_rank": "🥇 Umumiy reyting: <b>#{v}</b>\n",
        "weekly_title": "📅 <b>Haftalik natijalar</b> — {name}\n━━━━━━━━━━━━━━━━━━━\n",
        "weekly_lessons_detail": "📖 Darslar: <b>{n}</b> ta\n",
        "weekly_ex_detail": "✏️ Mashqlar: <b>{correct}/{total}</b> to'g'ri\n",
        "weekly_pts_detail": "⭐ Haftalik ball: <b>{v}</b>\n",
        "weekly_rank_detail": "📈 Haftalik reyting: <b>#{v}</b> o'rin\n",
        "monthly_title": "📆 <b>Oylik natijalar</b> — {name}\n━━━━━━━━━━━━━━━━━━━\n",
        "monthly_pts": "⭐ Oylik ball: <b>{v}</b>\n",
        "monthly_rank": "📈 Oylik reyting: <b>#{v}</b> o'rin\n",
        "achievements_line": "🎖 <b>So'nggi yutuqlar:</b> {badges}\n",
        "rankings_header": "🏆 <b>Haftalik reyting</b>\n━━━━━━━━━━━━━━━━━━━\n",
        "rankings_ex_title": "🏋️ <b>Mashq reytingi (bu hafta):</b>\n",
        "rankings_proj_title": "\n📌 <b>Loyiha reytingi (jami):</b>\n",
        "rankings_ex_row": "{medal}{rank}. {name} — <b>{pts}</b> ball\n",
        "rankings_proj_row": "{medal}{rank}. {name} — {approved} ta ✅ (<b>{pts}</b> ball)\n",
        "rankings_separator": "━━━\n",
        "rankings_my_child_ex": "👤 <b>{rank}. {name}</b> — {pts} ball\n",
        "rankings_my_child_proj": "👤 <b>{rank}. {name}</b> — {approved} ta ✅ ({pts} ball)\n",
        "rankings_no_ex": "Bu hafta mashq bajarilmagan\n",
        "rankings_no_proj": "Hali tasdiqlangan loyiha yo'q\n",
        "choose_lang": "🌐 Tilni tanlang / Выберите язык:",
        "lang_set": "✅ Til o'zgartirildi: <b>O'zbek</b>",
        # Game session report keys (immediate + daily rollup)
        "gs_header": "🎮 <b>O'yin sessiyasi tugadi</b>\n━━━━━━━━━━━━━━━━━━━\n",
        "gs_session_title": "📌 <b>{title}</b>\n",
        "gs_child_line": "👤 <b>{name}</b>\n",
        "gs_rank_line": "🏆 O'rin: <b>#{rank}</b> / {total}\n",
        "gs_score_line": "⭐ Ball: <b>{pts}</b>  |  ✏️ {correct}/{total} to'g'ri\n",
        "gs_no_answers": "ℹ️ Farzandingiz bu sessiyada javob bermadi.\n",
        "gs_daily_header": "\n🎮 <b>Bugungi o'yinlar</b>\n━━━━━━━━━━━━━━━━━━━\n",
        "gs_daily_child_header": "\n👤 <b>{name}</b>\n",
        "gs_daily_session_line": "  • <i>{title}</i> — #{rank}/{total}, {pts} ball\n",
    },
    "ru": {
        # ── group chats ──
        "grp_intro": (
            "👋 Привет! Я <b>Gennis Parent Bot</b>.\n\n"
            "Группу подключает учитель на платформе: в разделе <b>«Telegram бот»</b> нажмите "
            "«Добавить группу» и добавьте меня в эту группу по ссылке. Какие ученики попадут в отчёт, "
            "учитель выбирает там же. Результаты приходят каждый день в <b>20:00</b> одним общим сообщением.\n\n"
            "/royxat — ученики, подключённые к этой группе\n"
            "/til — сменить язык группы (только администраторы)"
        ),
        "grp_admin_only": "🔒 Эта команда только для администраторов группы.",
        "grp_admin_check_failed": "⚠️ Не удалось проверить, что вы администратор. Попробуйте позже.",
        "grp_linked": (
            "✅ Группа подключена для <b>{teacher}</b>.\n"
            "Учеников выберите на платформе в разделе «Telegram бот». Результаты будут приходить сюда каждый день в 20:00."
        ),
        "grp_link_invalid": "⚠️ Ссылка устарела или уже использована. Получите новую на платформе через «Добавить группу».",
        "grp_link_taken": "⚠️ Эта группа подключена к другому учителю.",
        "grp_unavailable": "⚠️ Платформа временно не отвечает. Попробуйте позже.",
        "grp_not_linked": "📭 Эта группа ещё не подключена на платформе.\nНа платформе в разделе «Telegram бот» нажмите «Добавить группу».",
        "grp_list_title": "📋 <b>{title}</b>: учеников {n}\n",
        "grp_list_empty": "📭 Ученики не выбраны.\nВыберите их на платформе в разделе «Telegram бот».",
        "grp_lang_set": "🌐 Язык группы: Русский",
        "grp_daily_header": "🌙 <b>Ежедневный отчёт</b> — {date}\n━━━━━━━━━━━━━━━━━━━\n",
        "grp_student_line": (
            "👤 <b>{name}</b>\n"
            "   🏆 {total} баллов (#{rank})  •  📖 {lessons} уроков  •  ✏️ {correct}/{ex_total} упражнений\n"
            "   ⭐ За неделю: <b>{wpts}</b> баллов (#{wrank})\n"
        ),
        "grp_student_missing": "⚠️ <b>{name}</b> — данные не получены\n",
        "grp_courses_head": "   🎓 Курсы: <b>{done}/{n}</b> завершено\n",
        "grp_courses_none": "   🎓 Курсы: не записан\n",
        "grp_course_done": "   ✅ {title}\n",
        "grp_course_prog": "   📘 {title} — {done}/{total} уроков ({pct}%)\n",
        "grp_courses_more": "   … ещё +{n} курсов\n",
        "welcome": (
            "👋 Привет! Добро пожаловать в <b>Gennis Parent Bot</b>!\n\n"
            "Этот бот будет автоматически отправлять вам\n"
            "ежедневные результаты вашего ребёнка — без пароля.\n\n"
            "👇 Начните с поиска вашего ребёнка:"
        ),
        "btn_search": "🔍 Найти ребёнка",
        "btn_my_children": "👨‍👧 Мои дети",
        "btn_unsubscribe": "❌ Отменить подписку",
        "btn_language": "🌐 Язык: Русский",
        "ask_name": "👤 Введите <b>имя или фамилию</b> вашего ребёнка:",
        "search_too_short": "⚠️ Введите минимум 2 символа.",
        "search_error": "⚠️ Ошибка при поиске. Попробуйте позже.",
        "not_found": "😔 По запросу <b>{q}</b> ученик не найден.\nПроверьте имя и попробуйте снова.",
        "found": "✅ Найдено <b>{n}</b> учеников.\nВыберите вашего ребёнка 👇",
        "already_subscribed": "✅ Вы уже подписаны на этого ученика!",
        "subscribed": "🎉 Ежедневный отчёт для <b>{name}</b> включён!\n\n📅 Каждый день в <b>20:00</b> вы будете получать результаты.",
        "cancel": "❌ Поиск отменён.",
        "no_subs": "📭 Вы ещё не подписаны ни на одного ученика.\n🔍 Найдите вашего ребёнка:",
        "my_children_title": "👨‍👧 Ваши дети ({n}).\nВыберите для просмотра результатов 👇",
        "stats_error": "⚠️ Не удалось получить данные.",
        "no_active_subs": "📭 Нет активных подписок.",
        "ask_unsub": "🗑 От кого отменить подписку?",
        "unsubbed": "✅ Ежедневный отчёт для <b>{name}</b> отменён.",
        "main_menu": "🏠 Главное меню:",
        "btn_add_new": "➕ Добавить",
        "btn_back": "⬅️ Назад",
        "btn_cancel": "❌ Отмена",
        "btn_overview": "📊 Общая",
        "btn_today": "☀️ Сегодня",
        "btn_weekly": "📅 Неделя",
        "btn_monthly": "📆 Месяц",
        "daily_header": "🌙 <b>Ежедневный отчёт</b>\n━━━━━━━━━━━━━━━━━━━\n",
        "weekly_report_header": "📊 <b>Еженедельный отчёт</b> — {name}\n━━━━━━━━━━━━━━━━━━━\n",
        "weekly_report_total": "🏆 Всего баллов: <b>{total}</b>  |  🥇 <b>#{rank}</b>\n",
        "weekly_report_activity": "📅 <b>За эту неделю:</b>\n   📖 {lessons} уроков  •  ✏️ {correct}/{total} верно\n   ⭐ <b>{pts}</b> баллов  •  📈 Неделя: <b>#{wrank}</b> место\n",
        "weekly_report_projects": "🗂 <b>Проекты:</b>\n",
        "weekly_report_no_projects": "🗂 Проектов нет\n",
        "stats_title": "📊 Результаты <b>{name}</b>\n━━━━━━━━━━━━━━━━━━━\n",
        "total_pts": "🏆 Всего баллов: <b>{v}</b>  |  🥇 Рейтинг: <b>#{rank}</b>\n",
        "weekly_header": "📅 <b>За эту неделю:</b>\n",
        "weekly_activity": "   📖 {lessons} уроков  •  ✏️ {correct}/{total} верно\n",
        "weekly_score": "   ⭐ <b>{pts}</b> баллов  •  📈 Неделя: <b>#{rank}</b> место\n",
        "separator": "━━━━━━━━━━━━━━━━━━━\n",
        "lessons": "   📖 Уроки: {done}/{total}\n",
        "exercises": "   ✏️ Задания: {correct}/{total} верно\n",
        "no_projects": "",
        "project_line": "   {emoji} Проект{grade}{pts}\n",
        "grade_label": " | Оценка: {v}",
        "pts_label": " | +{v} балл",
        "today_title": "☀️ <b>Сегодня</b> — {name}\n━━━━━━━━━━━━━━━━━━━\n",
        "today_pts": "⭐ Баллы за сегодня: <b>{v}</b>\n",
        "today_rank": "🥇 Общий рейтинг: <b>#{v}</b>\n",
        "weekly_title": "📅 <b>За эту неделю</b> — {name}\n━━━━━━━━━━━━━━━━━━━\n",
        "weekly_lessons_detail": "📖 Уроков: <b>{n}</b>\n",
        "weekly_ex_detail": "✏️ Задания: <b>{correct}/{total}</b> верно\n",
        "weekly_pts_detail": "⭐ Баллов за неделю: <b>{v}</b>\n",
        "weekly_rank_detail": "📈 Рейтинг недели: <b>#{v}</b> место\n",
        "monthly_title": "📆 <b>За месяц</b> — {name}\n━━━━━━━━━━━━━━━━━━━\n",
        "monthly_pts": "⭐ Баллов за месяц: <b>{v}</b>\n",
        "monthly_rank": "📈 Рейтинг месяца: <b>#{v}</b> место\n",
        "achievements_line": "🎖 <b>Последние достижения:</b> {badges}\n",
        "rankings_header": "🏆 <b>Еженедельный рейтинг</b>\n━━━━━━━━━━━━━━━━━━━\n",
        "rankings_ex_title": "🏋️ <b>Рейтинг заданий (эта неделя):</b>\n",
        "rankings_proj_title": "\n📌 <b>Рейтинг проектов (всего):</b>\n",
        "rankings_ex_row": "{medal}{rank}. {name} — <b>{pts}</b> балл\n",
        "rankings_proj_row": "{medal}{rank}. {name} — {approved} ✅ (<b>{pts}</b> балл)\n",
        "rankings_separator": "━━━\n",
        "rankings_my_child_ex": "👤 <b>{rank}. {name}</b> — {pts} балл\n",
        "rankings_my_child_proj": "👤 <b>{rank}. {name}</b> — {approved} ✅ ({pts} балл)\n",
        "rankings_no_ex": "На этой неделе заданий не выполнено\n",
        "rankings_no_proj": "Одобренных проектов пока нет\n",
        "choose_lang": "🌐 Tilni tanlang / Выберите язык:",
        "lang_set": "✅ Язык изменён: <b>Русский</b>",
        # Game session report keys (immediate + daily rollup)
        "gs_header": "🎮 <b>Игровая сессия завершена</b>\n━━━━━━━━━━━━━━━━━━━\n",
        "gs_session_title": "📌 <b>{title}</b>\n",
        "gs_child_line": "👤 <b>{name}</b>\n",
        "gs_rank_line": "🏆 Место: <b>#{rank}</b> / {total}\n",
        "gs_score_line": "⭐ Балл: <b>{pts}</b>  |  ✏️ {correct}/{total} верно\n",
        "gs_no_answers": "ℹ️ Ваш ребёнок не отвечал в этой сессии.\n",
        "gs_daily_header": "\n🎮 <b>Сегодняшние игры</b>\n━━━━━━━━━━━━━━━━━━━\n",
        "gs_daily_child_header": "\n👤 <b>{name}</b>\n",
        "gs_daily_session_line": "  • <i>{title}</i> — #{rank}/{total}, {pts} балл\n",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    text = TEXTS.get(lang, TEXTS["uz"]).get(key, key)
    return text.format(**kwargs) if kwargs else text
