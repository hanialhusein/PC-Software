from utils.helpers import is_admin
from utils.state_manager import (
    get_program_context, get_state, get_state_data, update_state_data,
    set_state, clear_state
)
from db.database import (
    delete_software, delete_category, get_all_user_ids,
    get_category, get_software, get_root_categories, get_subcategories,
    get_software_in_category, update_category, update_software,
    add_software_file, remove_software_file
)
from utils.keyboards import cancel_inline, categories_inline, confirm_inline, programs_inline
import time


def register(bot):

    @bot.callback_query_handler(func=lambda c: c.data == "edit_root_menu")
    def edit_root_menu(call):
        if not is_admin(call.from_user.id): return
        from utils.keyboards import root_edit_inline
        bot.edit_message_reply_markup(
            call.message.chat.id,
            call.message.message_id,
            reply_markup=root_edit_inline(),
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("edit_category_menu:"))
    def edit_category_menu(call):
        if not is_admin(call.from_user.id): return
        category_id = call.data.split(":", 1)[1]
        if not get_category(category_id):
            bot.answer_callback_query(call.id, "الفئة غير موجودة.", show_alert=True)
            return
        from utils.keyboards import category_edit_inline
        bot.edit_message_reply_markup(
            call.message.chat.id,
            call.message.message_id,
            reply_markup=category_edit_inline(category_id),
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("delete_program_menu:"))
    def delete_program_menu(call):
        if not is_admin(call.from_user.id): return
        category_id = call.data.split(":", 1)[1]
        programs = get_software_in_category(category_id)
        if not programs:
            bot.answer_callback_query(call.id, "لا توجد برامج لحذفها هنا.", show_alert=True)
            return
        set_state(call.from_user.id, "del_prog_select", {
            "return_context": {"type": "category", "cat_id": category_id},
            "source_message_id": call.message.message_id,
        })
        bot.send_message(
            call.message.chat.id,
            "🗑️ اختر البرنامج الذي تريد حذفه:",
            reply_markup=programs_inline(programs),
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("delete_program_select:"))
    def delete_program_selected(call):
        if not is_admin(call.from_user.id): return
        sw_id = call.data.split(":", 1)[1]
        sw = get_software(sw_id)
        if not sw:
            bot.answer_callback_query(call.id, "البرنامج غير موجود!", show_alert=True)
            return
        selection = get_state_data(call.from_user.id)
        set_state(call.from_user.id, "del_prog_confirm", {
            "sw_id": sw_id,
            "name": sw["name"],
            "return_context": selection.get("return_context"),
            "cancel_context": selection.get("return_context"),
            "action_message_id": call.message.message_id,
            "source_message_id": selection.get("source_message_id"),
        })
        bot.edit_message_text(
            f"هل تريد حذف البرنامج *{sw['name']}*؟",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=confirm_inline("delprog", sw_id),
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("edit_category_description:"))
    def edit_category_description(call):
        if not is_admin(call.from_user.id): return
        category_id = call.data.split(":", 1)[1]
        category = get_category(category_id)
        if not category:
            bot.answer_callback_query(call.id, "الفئة غير موجودة.", show_alert=True)
            return
        set_state(call.from_user.id, "edit_category_description", {
            "category_id": category_id,
            "return_context": {"type": "category", "cat_id": category_id},
            "cancel_context": {"type": "category", "cat_id": category_id},
            "action_message_id": call.message.message_id,
        })
        bot.edit_message_text(
            "أرسل وصف الفئة الجديد:",
            call.message.chat.id,
            call.message.message_id,
            reply_markup=cancel_inline(),
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("add_program_menu:"))
    def add_program_from_category(call):
        if not is_admin(call.from_user.id): return
        category_id = call.data.split(":", 1)[1]
        category = get_category(category_id)
        if not category:
            bot.answer_callback_query(call.id, "الفئة غير موجودة.", show_alert=True)
            return
        set_state(call.from_user.id, "add_prog_name", {
            "category_id": category_id,
            "return_context": {"type": "category", "cat_id": category_id},
            "cancel_context": {"type": "category", "cat_id": category_id},
            "action_message_id": call.message.message_id,
            "prompt_message_id": call.message.message_id,
        })
        bot.edit_message_text(
            f"➕ *إضافة برنامج داخل {category['name']}*\n\nاسم البرنامج؟",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=cancel_inline(),
        )
        bot.answer_callback_query(call.id)

    # ── Choose a category to delete from the current menu ────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("delete_category_menu:"))
    def delete_category_menu(call):
        if not is_admin(call.from_user.id): return
        parent_id = call.data.split(":", 1)[1]
        categories = (
            get_root_categories()
            if parent_id == "root"
            else get_subcategories(parent_id)
        )
        if not categories:
            bot.answer_callback_query(call.id, "لا توجد فئات لحذفها هنا.", show_alert=True)
            return
        set_state(call.from_user.id, "del_cat_select", {
            "return_context": (
                {"type": "root"}
                if parent_id == "root"
                else {"type": "category", "cat_id": parent_id}
            ),
            "cancel_context": None,
            "source_message_id": call.message.message_id,
        })
        bot.send_message(
            call.message.chat.id,
            "🗑️ اختر الفئة التي تريد حذفها:",
            reply_markup=categories_inline(categories, prefix="delete_category_select"),
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("delete_category_select:"))
    def delete_category_selected(call):
        if not is_admin(call.from_user.id): return
        cat_id = call.data.split(":", 1)[1]
        category = get_category(cat_id)
        if not category:
            bot.answer_callback_query(call.id, "الفئة غير موجودة.", show_alert=True)
            return
        selection_data = get_state_data(call.from_user.id)
        set_state(call.from_user.id, "del_cat_confirm", {
            "cat_id": cat_id,
            "name": category["name"],
            "return_context": selection_data.get("return_context", {"type": "root"}),
            "cancel_context": None,
            "action_message_id": call.message.message_id,
            "source_message_id": selection_data.get("source_message_id"),
        })
        bot.edit_message_text(
            f"هل تريد حذف فئة *{category['name']}* وكل برامجها؟",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=confirm_inline("delcat", cat_id),
        )
        bot.answer_callback_query(call.id)

    # ── Add a category from a category menu ──────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("add_category_menu:"))
    def add_category_from_menu(call):
        if not is_admin(call.from_user.id): return
        parent_id = call.data.split(":", 1)[1]
        if parent_id == "root":
            parent_id = None
            prompt = "➕ *إضافة فئة رئيسية*\n\nاسم الفئة؟"
        else:
            parent = get_category(parent_id)
            if not parent:
                bot.answer_callback_query(call.id, "الفئة غير موجودة.", show_alert=True)
                return
            prompt = f"➕ *إضافة فئة فرعية داخل {parent['name']}*\n\nاسم الفئة؟"
        set_state(call.from_user.id, "add_cat_name", {
            "parent_id": parent_id,
            "return_context": (
                {"type": "root"}
                if parent_id is None
                else {"type": "category", "cat_id": parent_id}
            ),
            "cancel_context": None,
            "action_message_id": call.message.message_id,
        })
        prompt_message = bot.send_message(
            call.message.chat.id,
            prompt,
            parse_mode="Markdown",
            reply_markup=cancel_inline(),
        )
        update_state_data(
            call.from_user.id,
            prompt_message_id=prompt_message.message_id,
            action_message_id=call.message.message_id,
        )
        bot.answer_callback_query(call.id)

    # ── Category picker during /add ───────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("addprog_cat:"))
    def addprog_cat_selected(call):
        if not is_admin(call.from_user.id): return
        cat_id = call.data.split(":")[1]
        cat    = get_category(cat_id)
        update_state_data(call.from_user.id, category_id=cat_id)
        set_state(call.from_user.id, "add_prog_link64", get_state_data(call.from_user.id))
        update_state_data(call.from_user.id, prompt_message_id=call.message.message_id)
        bot.edit_message_text(
            f"✅ الفئة: *{cat['name']}*\n\nالآن أرسل ملف 64bit:\n(أو /skip للتخطي)",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=cancel_inline(),
        )
        bot.answer_callback_query(call.id)

    # ── Parent category picker during /addcat ─────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("addcat_parent:"))
    def addcat_parent_selected(call):
        if not is_admin(call.from_user.id): return
        parent_id = call.data.split(":")[1]
        parent    = get_category(parent_id)
        update_state_data(call.from_user.id, parent_id=parent_id)
        set_state(call.from_user.id, "add_cat_name", get_state_data(call.from_user.id))
        bot.edit_message_text(
            f"✅ الفئة الرئيسية: *{parent['name']}*\n\nاسم الفئة الفرعية؟",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=cancel_inline(),
        )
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
            bot.edit_message_text(
                "اسم الفئة الرئيسية الجديدة?",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=cancel_inline(),
            )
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
        edit_data = {
            "sw_id": sw_id,
            "field": field,
            "return_context": {
                "type": "program",
                "sw_id": sw_id,
                "category_id": get_program_context(call.from_user.id),
            },
            "cancel_context": {"type": "program_editor", "sw_id": sw_id},
            "action_message_id": call.message.message_id,
        }
        set_state(call.from_user.id, "edit_prog_value", edit_data)
        if field == "category_id":
            from db.database import get_root_categories, get_subcategories
            categories = []
            for root in get_root_categories():
                categories.append(root)
                categories.extend(get_subcategories(root["_id"]))
            bot.edit_message_text(
                "اختر الفئة الجديدة:",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=categories_inline(categories, prefix="edit_category_select"),
            )
        else:
            bot.edit_message_text(
                f"أرسل القيمة الجديدة لـ *{field}*:",
                call.message.chat.id,
                call.message.message_id,
                parse_mode="Markdown",
                reply_markup=cancel_inline(),
            )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("edit_category_select:"))
    def edit_category_selected(call):
        if not is_admin(call.from_user.id): return
        category_id = call.data.split(":", 1)[1]
        data = get_state_data(call.from_user.id)
        category = get_category(category_id)
        if not category or data.get("field") != "category_id":
            bot.answer_callback_query(call.id, "الفئة غير موجودة.", show_alert=True)
            return
        update_software(data["sw_id"], category_id=category_id)
        clear_state(call.from_user.id)
        bot.send_message(call.message.chat.id, "✅ تم تحديث *الفئة*.", parse_mode="Markdown")
        from handlers.admin import _restore_action_menu
        _restore_action_menu(bot, call.message.chat.id, call.from_user.id,
                             data.get("return_context"), data.get("action_message_id"))
        bot.answer_callback_query(call.id)

    # ── Add a file to a program from its details screen ──────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("add_file:"))
    def add_file_selected(call):
        if not is_admin(call.from_user.id): return
        _, sw_id, arch = call.data.split(":")
        if arch not in ("32", "64"):
            bot.answer_callback_query(call.id, "معمارية غير صحيحة.", show_alert=True)
            return
        sw = get_software(sw_id)
        if not sw:
            bot.answer_callback_query(call.id, "البرنامج غير موجود!", show_alert=True)
            return
        set_state(call.from_user.id, "add_program_file", {
            "sw_id": sw_id,
            "arch": arch,
            "name": sw["name"],
            "return_context": {
                "type": "program",
                "sw_id": sw_id,
                "category_id": get_program_context(call.from_user.id),
            },
            "cancel_context": {"type": "program_editor", "sw_id": sw_id},
            "action_message_id": call.message.message_id,
        })
        bot.edit_message_text(
            f"أرسل ملف *{sw['name']}* الخاص بـ {arch}bit الآن:\n\n"
            "أرسل الملف أو اضغط إلغاء.",
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
            reply_markup=cancel_inline(),
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("delete_file_menu:"))
    def delete_file_menu(call):
        if not is_admin(call.from_user.id): return
        sw_id = call.data.split(":", 1)[1]
        sw = get_software(sw_id)
        if not sw:
            bot.answer_callback_query(call.id, "البرنامج غير موجود!", show_alert=True)
            return
        from utils.keyboards import _file_ids
        buttons = []
        for arch in ("64", "32"):
            for index, _ in enumerate(_file_ids(sw, arch)):
                buttons.append((f"🗑️ حذف ملف {arch}bit #{index + 1}",
                                f"delete_file:{sw_id}:{arch}:{index}"))
        if not buttons:
            bot.answer_callback_query(call.id, "لا توجد ملفات لحذفها.", show_alert=True)
            return
        from utils.keyboards import simple_inline
        bot.edit_message_reply_markup(
            call.message.chat.id,
            call.message.message_id,
            reply_markup=simple_inline(buttons + [("🔙 رجوع", f"edit_program:{sw_id}")]),
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda c: c.data.startswith("delete_file:"))
    def delete_file_selected(call):
        if not is_admin(call.from_user.id): return
        _, sw_id, arch, index_text = call.data.split(":")
        sw = get_software(sw_id)
        from utils.keyboards import _file_ids
        files = _file_ids(sw, arch) if sw else []
        index = int(index_text)
        if index >= len(files):
            bot.answer_callback_query(call.id, "الملف غير موجود.", show_alert=True)
            return
        remove_software_file(sw_id, arch, files[index])
        bot.answer_callback_query(call.id, "تم حذف الملف.")
        from utils.keyboards import program_edit_inline
        bot.edit_message_reply_markup(
            call.message.chat.id,
            call.message.message_id,
            reply_markup=program_edit_inline(sw_id),
        )

    # ── Delete program from its details screen ───────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("delete_prog:"))
    def delete_prog_selected(call):
        if not is_admin(call.from_user.id): return
        sw_id = call.data.split(":")[1]
        sw = get_software(sw_id)
        if not sw:
            bot.answer_callback_query(call.id, "البرنامج غير موجود!", show_alert=True)
            return
        set_state(call.from_user.id, "del_prog_confirm", {
            "sw_id": sw_id,
            "name": sw["name"],
            "return_context": {
                "type": "category",
                "cat_id": get_program_context(call.from_user.id),
            },
            "cancel_context": {"type": "program_editor", "sw_id": sw_id},
            "action_message_id": call.message.message_id,
        })
        bot.edit_message_reply_markup(
            call.message.chat.id,
            call.message.message_id,
            reply_markup=confirm_inline("delprog", sw_id),
        )
        bot.answer_callback_query(call.id)

    # ── Confirm delete program ────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("confirm_delprog:"))
    def confirm_del_prog(call):
        if not is_admin(call.from_user.id): return
        sw_id = call.data.split(":")[1]
        data  = get_state_data(call.from_user.id)
        delete_software(sw_id)
        clear_state(call.from_user.id)
        bot.send_message(call.message.chat.id,
                 f"🗑️ تم حذف *{data.get('name', sw_id)}* بنجاح.",
                 parse_mode="Markdown")
        source_message_id = data.get("source_message_id")
        if source_message_id and source_message_id != data.get("action_message_id"):
            try:
                bot.delete_message(call.message.chat.id, source_message_id)
            except Exception:
                pass
        from handlers.admin import _restore_action_menu
        _restore_action_menu(bot, call.message.chat.id, call.from_user.id,
                     data.get("return_context"), data.get("action_message_id"))
        bot.answer_callback_query(call.id)

    # ── Confirm delete category ───────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("confirm_delcat:"))
    def confirm_del_cat(call):
        if not is_admin(call.from_user.id): return
        cat_id = call.data.split(":")[1]
        data   = get_state_data(call.from_user.id)
        delete_category(cat_id)
        clear_state(call.from_user.id)
        confirmation = f"🗑️ تم حذف فئة *{data.get('name', cat_id)}* وكل برامجها."
        bot.edit_message_text(
            confirmation,
            call.message.chat.id,
            call.message.message_id,
            parse_mode="Markdown",
        )
        source_message_id = data.get("source_message_id")
        if source_message_id and source_message_id != data.get("action_message_id"):
            try:
                bot.delete_message(call.message.chat.id, source_message_id)
            except Exception:
                pass
        action_message_id = data.get("action_message_id")
        if action_message_id and action_message_id != call.message.message_id:
            try:
                bot.delete_message(call.message.chat.id, action_message_id)
            except Exception:
                pass
        from handlers.admin import _restore_action_menu
        _restore_action_menu(bot, call.message.chat.id, call.from_user.id,
                             data.get("return_context"))
        bot.answer_callback_query(call.id)

    # ── Confirm broadcast ─────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data == "confirm_broadcast:all")
    def confirm_broadcast(call):
        if not is_admin(call.from_user.id): return
        data    = get_state_data(call.from_user.id)
        source_chat_id = data.get("source_chat_id")
        source_message_id = data.get("source_message_id")
        clear_state(call.from_user.id)

        user_ids = get_all_user_ids()
        bot.edit_message_text(f"📤 جاري الإرسال لـ {len(user_ids)} مستخدم...",
                              call.message.chat.id, call.message.message_id)

        success, failed = 0, 0
        for uid in user_ids:
            try:
                bot.copy_message(uid, source_chat_id, source_message_id)
                success += 1
                time.sleep(0.04)  # ~25 messages/second, below Telegram's limit
            except Exception:
                failed += 1

        bot.send_message(call.message.chat.id,
                         f"✅ تم الإرسال\n✔️ نجح: {success}\n❌ فشل: {failed}")
        bot.answer_callback_query(call.id)

    # ── Cancel ────────────────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data == "cancel_action")
    def cancel_action(call):
        data = get_state_data(call.from_user.id)
        clear_state(call.from_user.id)
        bot.edit_message_text("❌ تم الإلغاء.", call.message.chat.id, call.message.message_id)
        from handlers.admin import _restore_action_menu
        _restore_action_menu(bot, call.message.chat.id, call.from_user.id,
                             data.get("cancel_context"), data.get("action_message_id"))
        bot.answer_callback_query(call.id)
