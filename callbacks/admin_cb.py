from utils.helpers import is_admin
from utils.state_manager import (
    get_state, get_state_data, update_state_data, set_state, clear_state
)
from db.database import (
    delete_software, delete_category, get_all_user_ids,
    get_category, update_software
)
import time


def register(bot):

    # ── Category picker during /add ───────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("addprog_cat:"))
    def addprog_cat_selected(call):
        if not is_admin(call.from_user.id): return
        cat_id = call.data.split(":")[1]
        cat    = get_category(cat_id)
        update_state_data(call.from_user.id, category_id=cat_id)
        set_state(call.from_user.id, "add_prog_link64", get_state_data(call.from_user.id))
        bot.edit_message_text(f"✅ الفئة: *{cat['name']}*\n\nالآن أرسل رابط 64bit أو الملف مباشرة:\n(أو /skip للتخطي)",
                              call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        bot.answer_callback_query(call.id)

    # ── Parent category picker during /addcat ─────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("addcat_parent:"))
    def addcat_parent_selected(call):
        if not is_admin(call.from_user.id): return
        parent_id = call.data.split(":")[1]
        parent    = get_category(parent_id)
        update_state_data(call.from_user.id, parent_id=parent_id)
        set_state(call.from_user.id, "add_cat_name", get_state_data(call.from_user.id))
        bot.edit_message_text(f"✅ الفئة الرئيسية: *{parent['name']}*\n\nاسم الفئة الفرعية؟",
                              call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        bot.answer_callback_query(call.id)

    # ── Cat type picker (root vs sub) during /addcat ──────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("cattype:"))
    def cattype_selected(call):
        if not is_admin(call.from_user.id): return
        from db.database import get_root_categories
        from utils.keyboards import categories_inline
        cat_type = call.data.split(":")[1]
        if cat_type == "root":
            update_state_data(call.from_user.id, cat_type="root", parent_id=None)
            set_state(call.from_user.id, "add_cat_name", get_state_data(call.from_user.id))
            bot.edit_message_text("اسم الفئة الرئيسية الجديدة؟",
                                  call.message.chat.id, call.message.message_id)
        else:
            update_state_data(call.from_user.id, cat_type="sub")
            roots = get_root_categories()
            kb = categories_inline(roots, prefix="addcat_parent")
            bot.edit_message_text("اختر الفئة الرئيسية:",
                                  call.message.chat.id, call.message.message_id,
                                  reply_markup=kb)
        bot.answer_callback_query(call.id)

    # ── Edit field picker ─────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("edit_field:"))
    def edit_field_selected(call):
        if not is_admin(call.from_user.id): return
        _, sw_id, field = call.data.split(":")
        update_state_data(call.from_user.id, sw_id=sw_id, field=field)
        set_state(call.from_user.id, "edit_prog_value", get_state_data(call.from_user.id))
        bot.edit_message_text(f"أرسل القيمة الجديدة لـ *{field}*:",
                              call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        bot.answer_callback_query(call.id)

    # ── Confirm delete program ────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("confirm_delprog:"))
    def confirm_del_prog(call):
        if not is_admin(call.from_user.id): return
        sw_id = call.data.split(":")[1]
        data  = get_state_data(call.from_user.id)
        delete_software(sw_id)
        clear_state(call.from_user.id)
        bot.edit_message_text(f"🗑️ تم حذف *{data.get('name', sw_id)}* بنجاح.",
                              call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        bot.answer_callback_query(call.id)

    # ── Confirm delete category ───────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("confirm_delcat:"))
    def confirm_del_cat(call):
        if not is_admin(call.from_user.id): return
        cat_id = call.data.split(":")[1]
        data   = get_state_data(call.from_user.id)
        delete_category(cat_id)
        clear_state(call.from_user.id)
        bot.edit_message_text(f"🗑️ تم حذف فئة *{data.get('name', cat_id)}* وكل برامجها.",
                              call.message.chat.id, call.message.message_id, parse_mode="Markdown")
        bot.answer_callback_query(call.id)

    # ── Confirm broadcast ─────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data == "confirm_broadcast:all")
    def confirm_broadcast(call):
        if not is_admin(call.from_user.id): return
        data    = get_state_data(call.from_user.id)
        message = data.get("text", "")
        clear_state(call.from_user.id)

        user_ids = get_all_user_ids()
        bot.edit_message_text(f"📤 جاري الإرسال لـ {len(user_ids)} مستخدم...",
                              call.message.chat.id, call.message.message_id)

        success, failed = 0, 0
        for uid in user_ids:
            try:
                bot.send_message(uid, message, parse_mode="Markdown")
                success += 1
                time.sleep(0.05)  # Telegram rate limit
            except Exception:
                failed += 1

        bot.send_message(call.message.chat.id,
                         f"✅ تم الإرسال\n✔️ نجح: {success}\n❌ فشل: {failed}")
        bot.answer_callback_query(call.id)

    # ── Cancel ────────────────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data == "cancel_action")
    def cancel_action(call):
        clear_state(call.from_user.id)
        bot.edit_message_text("❌ تم الإلغاء.", call.message.chat.id, call.message.message_id)
        bot.answer_callback_query(call.id)
