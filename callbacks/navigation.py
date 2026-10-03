from db.database import (
    get_root_categories, get_subcategories, get_software_in_category,
    get_category, get_software, search_software
)
from utils.state_manager import (
    push_nav,
    pop_nav,
    current_cat,
    reset_nav,
    set_program_context,
    get_program_context,
    clear_program_context,
    set_search_context,
    get_search_context,
    clear_search_context,
)
from utils.keyboards import (
    categories_keyboard, programs_keyboard, download_keyboard,
    search_results_keyboard,
)
from utils.helpers import is_admin, format_software_info

DESC_MAP = {
    "🔧 Runtimes": (
        "⚙️ *Runtimes*\n\n"
        "بالطبع أنك قد واجهت أخطاء عند تشغيل برامجك وألعابك 🎮\n"
        "قم بتنصيب حزمة Runtimes بالكامل لمواجهة تلك المشاكل."
    ),
    "VPN": (
        "🔒 *VPN*\n\n"
        "تطبيق Freedom VPN ينصح به وهو من أفضل التطبيقات الموجودة."
    ),
    "Compressors": "🗜️ *Compressors*\n\nبرامج ضغط وفك ضغط الملفات.",
    "Download Managers": (
        "⬇️ *Download Managers*\n\n"
        "هل لازلت تستخدم متصفحك لتنزيل الملفات؟\n"
        "استخدم أحد برامج التحميل هذه لتنزيل ملفاتك بشكل آمن وقابل للإيقاف وإعادة التشغيل."
    ),
    "Antiviruses": "🛡️ *Antiviruses*\n\nاحمِ جهازك من الفيروسات والبرامج الضارة.",
    "🪟 Windows Versions": (
        "🪟 *Windows Versions*\n\n"
        "للحصول على نسخة ويندوز مناسبة لجهازك، تواصل مع الدعم:\n\n"
        "@PC\\_Software\\_Support\\_Bot"
    ),
}


def _show_root(bot, chat_id, user_id, message_id=None):
    cats = get_root_categories()
    text = "🗂️ اختر القسم الذي تريده:"
    kb   = categories_keyboard(
        cats,
        show_back=False,
        show_home=False,
        add_category_callback="add_category_menu:root" if is_admin(user_id) else None,
        delete_category_callback="delete_category_menu:root" if is_admin(user_id) else None,
        add_program_callback=None,
        edit_category_callback="edit_root_menu" if is_admin(user_id) else None,
    )
    if message_id:
        bot.edit_message_text(text, chat_id, message_id, reply_markup=kb)
    else:
        bot.send_message(chat_id, text, reply_markup=kb)


def _show_category(bot, chat_id, user_id, cat_id, message_id=None):
    cat      = get_category(cat_id)
    subcats  = get_subcategories(cat_id)
    programs = get_software_in_category(cat_id)

    # Use custom description if available, otherwise generic header
    custom_description = cat.get("description")
    desc = custom_description or DESC_MAP.get(cat["name"], f"📂 *{cat['name']}*")
    description_parse_mode = "Markdown"

    if not subcats and not programs:
        # Empty category or special info-only category (e.g. Windows Versions)
        from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
        kb = InlineKeyboardMarkup()
        if is_admin(user_id):
            kb.row(InlineKeyboardButton(
                "✏️ تعديل", callback_data=f"edit_category_menu:{cat_id}", style="primary"
            ))
        kb.row(InlineKeyboardButton("🔙 رجوع", callback_data="back"),
               InlineKeyboardButton("🏠 الرئيسية", callback_data="home"))
        if message_id:
            bot.edit_message_text(desc, chat_id, message_id,
                                  parse_mode=description_parse_mode, reply_markup=kb)
        else:
            bot.send_message(chat_id, desc, parse_mode=description_parse_mode, reply_markup=kb)
        return

    kb = programs_keyboard(
        programs,
        subcategories=subcats,
        edit_category_callback=(
            f"edit_category_menu:{cat_id}" if is_admin(user_id) else None
        ),
    )
    if message_id:
        bot.edit_message_text(desc, chat_id, message_id,
                              parse_mode=description_parse_mode, reply_markup=kb)
    else:
        bot.send_message(chat_id, desc, parse_mode=description_parse_mode, reply_markup=kb)


def register(bot):

    # ── Category navigation ───────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("cat:"))
    def cat_selected(call):
        cat_id = call.data.split(":")[1]
        clear_program_context(call.from_user.id)
        push_nav(call.from_user.id, cat_id)
        _show_category(bot, call.message.chat.id, call.from_user.id,
                       cat_id, call.message.message_id)
        bot.answer_callback_query(call.id)

    # ── Program selected ──────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("prog:"))
    def prog_selected(call):
        sw_id = call.data.split(":")[1]
        sw    = get_software(sw_id)

        if not sw:
            bot.answer_callback_query(call.id, "البرنامج غير موجود!", show_alert=True)
            return

        current_category = current_cat(call.from_user.id)
        if current_category is not None:
            set_program_context(call.from_user.id, current_category)

        info = format_software_info(sw)
        kb   = download_keyboard(sw_id, sw, show_delete=is_admin(call.from_user.id))
        bot.edit_message_text(info, call.message.chat.id, call.message.message_id,
                              parse_mode="Markdown", reply_markup=kb)
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("search_prog:"))
    def search_program_selected(call):
        sw_id = call.data.split(":", 1)[1]
        sw = get_software(sw_id)
        if not sw:
            bot.answer_callback_query(call.id, "البرنامج غير موجود!", show_alert=True)
            return

        info = format_software_info(sw)
        kb = download_keyboard(
            sw_id,
            sw,
            show_delete=is_admin(call.from_user.id),
            back_callback="search_back",
        )
        bot.edit_message_text(
            info,
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=kb,
        )
        bot.answer_callback_query(call.id)

    # ── Admin program editor ─────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("edit_program:"))
    def edit_program_selected(call):
        if not is_admin(call.from_user.id): return
        sw_id = call.data.split(":", 1)[1]
        sw = get_software(sw_id)
        if not sw:
            bot.answer_callback_query(call.id, "البرنامج غير موجود!", show_alert=True)
            return
        from utils.keyboards import program_edit_inline
        bot.edit_message_reply_markup(
            call.message.chat.id,
            call.message.message_id,
            reply_markup=program_edit_inline(sw_id),
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("category_back:"))
    def category_back(call):
        cat_id = call.data.split(":", 1)[1]
        _show_category(bot, call.message.chat.id, call.from_user.id,
                       cat_id, call.message.message_id)
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data == "root_edit_back")
    def root_edit_back(call):
        _show_root(bot, call.message.chat.id, call.from_user.id,
                   call.message.message_id)
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("program_back:"))
    def program_back(call):
        if not is_admin(call.from_user.id): return
        sw_id = call.data.split(":", 1)[1]
        sw = get_software(sw_id)
        if not sw:
            bot.answer_callback_query(call.id, "البرنامج غير موجود!", show_alert=True)
            return
        bot.edit_message_text(
            format_software_info(sw),
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=download_keyboard(sw_id, sw, show_delete=True),
        )
        bot.answer_callback_query(call.id)

    # ── Back ──────────────────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data == "back")
    def go_back(call):
        user_id = call.from_user.id
        return_to = get_program_context(user_id)

        if return_to is not None:
            clear_program_context(user_id)
            _show_category(bot, call.message.chat.id, user_id,
                           return_to, call.message.message_id)
            bot.answer_callback_query(call.id)
            return

        pop_nav(user_id)
        cat_id = current_cat(user_id)

        if cat_id is None:
            _show_root(bot, call.message.chat.id, user_id, call.message.message_id)
        else:
            _show_category(bot, call.message.chat.id, user_id,
                           cat_id, call.message.message_id)
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data == "search_back")
    def search_back(call):
        query = get_search_context(call.from_user.id)
        if not query:
            bot.answer_callback_query(call.id, "نتائج البحث غير متاحة.", show_alert=True)
            return

        results = search_software(query)
        if not results:
            bot.edit_message_text(
                f"❌ لم أجد أي برنامج يطابق: {query}",
                call.message.chat.id,
                call.message.message_id,
            )
        else:
            bot.edit_message_text(
                f"🔍 نتائج البحث عن: {query}",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=search_results_keyboard(results),
            )
        bot.answer_callback_query(call.id)

    # ── Home ──────────────────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data == "home")
    def go_home(call):
        reset_nav(call.from_user.id)
        _show_root(bot, call.message.chat.id, call.from_user.id, call.message.message_id)
        bot.answer_callback_query(call.id)

    # ── Send file ─────────────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("send_file:"))
    def send_file(call):
        parts = call.data.split(":")
        _, sw_id, arch = parts[:3]
        sw  = get_software(sw_id)
        value = sw.get(f"file_id_{arch}") if sw else None
        files = value if isinstance(value, list) else ([value] if value else [])
        if files:
            failed = 0
            for fid in files:
                try:
                    bot.send_document(call.message.chat.id, fid,
                                      caption=f"📦 {sw['name']} ({arch}bit)")
                except Exception:
                    failed += 1
            if failed:
                bot.answer_callback_query(
                    call.id,
                    "❌ أحد الملفات غير صالح. احذفه وأعد رفعه لهذا البوت.",
                    show_alert=True,
                )
            else:
                bot.answer_callback_query(call.id)
        else:
            bot.answer_callback_query(call.id, "❌ الملف غير متوفر.", show_alert=True)

    # ── No link ───────────────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data == "no_link")
    def no_link(call):
        bot.answer_callback_query(call.id, "⚠️ الرابط غير متوفر حالياً.", show_alert=True)
