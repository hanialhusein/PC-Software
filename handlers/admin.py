from db.database import (
    is_admin, add_admin, remove_admin, get_all_admins,
    get_root_categories, get_subcategories, get_category_by_name,
    get_software_by_name, search_software, get_all_user_ids,
    insert_category, insert_software, update_software, delete_software,
    delete_category, update_category, add_software_file, count_users,
    get_all_software, get_user
)
from utils.state_manager import (
    set_state, get_state, get_state_data, update_state_data, clear_state
)
from utils.keyboards import (
    cancel_inline, categories_inline, confirm_inline, edit_fields_inline, simple_inline,
)
import time


def _admin_only(bot, msg):
    if not is_admin(msg.from_user.id):
        bot.send_message(msg.chat.id, "⛔ غير مصرح.")
        return False
    return True


def register(bot):

    # ── /admin ────────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["admin"])
    def admin_panel(msg):
        if not _admin_only(bot, msg): return
        text = (
            "🔧 *لوحة الأدمن*\n\n"
            "*إدارة البرامج:*\n"
            "/listcats — عرض الفئات\n"
            "/listprogs — عرض كل البرامج\n\n"
            "*إدارة الأدمنز:*\n"
            "/addadmin — إضافة أدمن\n"
            "/removeadmin — حذف أدمن\n"
            "/listadmins — عرض الأدمنز\n\n"
            "*المستخدمون:*\n"
            "/stats — إحصائيات\n"
        )
        bot.send_message(msg.chat.id, text, parse_mode="Markdown")

    # ── /stats ────────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["stats"])
    def stats(msg):
        if not _admin_only(bot, msg): return
        users  = count_users()
        progs  = len(get_all_software())
        admins = len(get_all_admins())
        bot.send_message(
            msg.chat.id,
            f"📊 *إحصائيات*\n\n"
            f"👥 المستخدمون: {users}\n"
            f"📦 البرامج: {progs}\n"
            f"🔧 الأدمنز: {admins}",
            parse_mode="Markdown"
        )

    # ── /listcats ─────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["listcats"])
    def list_cats(msg):
        if not _admin_only(bot, msg): return
        roots = get_root_categories()
        lines = []
        for r in roots:
            lines.append(f"📁 {r['name']}")
            for sub in get_subcategories(r["_id"]):
                lines.append(f"  └─ {sub['name']}")
        bot.send_message(msg.chat.id, "\n".join(lines) or "لا توجد فئات.")

    # ── /listprogs ────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["listprogs"])
    def list_progs(msg):
        if not _admin_only(bot, msg): return
        progs = get_all_software()
        if not progs:
            bot.send_message(msg.chat.id, "لا توجد برامج.")
            return
        lines = [f"{i+1}. {p['name']}" for i, p in enumerate(progs)]
        for i in range(0, len(lines), 50):
            bot.send_message(msg.chat.id, "\n".join(lines[i:i+50]))

    # ── /listadmins ───────────────────────────────────────────────────────────

    @bot.message_handler(commands=["listadmins"])
    def list_admins(msg):
        if not _admin_only(bot, msg): return
        admins = get_all_admins()
        if not admins:
            bot.send_message(msg.chat.id, "لا يوجد أدمنز.")
            return
        lines = []
        for a in admins:
            uname = f"@{a['username']}" if a.get("username") else "بدون يوزر"
            uname = uname.replace("_", r"\_")
            lines.append(f"• {uname} — `{a['user_id']}`")
        bot.send_message(msg.chat.id, "🔧 *الأدمنز:*\n" + "\n".join(lines), parse_mode="Markdown")

    # ── /addadmin ─────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["addadmin"])
    def addadmin_start(msg):
        if not _admin_only(bot, msg): return
        set_state(msg.from_user.id, "addadmin_id")
        bot.send_message(
            msg.chat.id,
            "➕ *إضافة أدمن*\n\nأرسل الـ user_id للمستخدم الجديد:\n_(يمكنك الحصول عليه من @userinfobot)_",
            parse_mode="Markdown"
        )

    # ── /removeadmin ──────────────────────────────────────────────────────────

    @bot.message_handler(commands=["removeadmin"])
    def removeadmin_start(msg):
        if not _admin_only(bot, msg): return
        admins = get_all_admins()
        if not admins:
            bot.send_message(msg.chat.id, "لا يوجد أدمنز لحذفهم.")
            return
        set_state(msg.from_user.id, "removeadmin_id")
        lines = []
        for a in admins:
            uname = f"@{a['username']}" if a.get("username") else "بدون يوزر"
            lines.append(f"• {uname} — `{a['user_id']}`")
        bot.send_message(
            msg.chat.id,
            "🗑️ *حذف أدمن*\n\nالأدمنز الحاليون:\n" + "\n".join(lines) + "\n\nأرسل الـ user_id للحذف:",
            parse_mode="Markdown"
        )

    # ── /broadcast ────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["broadcast"])
    def broadcast_start(msg):
        if not _admin_only(bot, msg): return
        set_state(msg.from_user.id, "broadcast_message")
        bot.send_message(
            msg.chat.id,
            "📢 *رسالة جماعية*\n\nأرسل النص أو الصورة أو الملف أو أي رسالة تريد بثها:",
            parse_mode="Markdown",
            reply_markup=cancel_inline(),
        )

    # ─────────────────────────────────────────────────────────────────────────
    # UNIVERSAL FSM HANDLER
    # ─────────────────────────────────────────────────────────────────────────

    @bot.message_handler(
        func=lambda m: is_admin(m.from_user.id) and get_state(m.from_user.id) is not None,
        content_types=[
            "text", "audio", "document", "photo", "sticker", "video",
            "video_note", "voice", "location", "contact", "poll", "venue",
            "animation",
        ]
    )
    def fsm_handler(msg):
        user_id = msg.from_user.id
        state   = get_state(user_id)
        data    = get_state_data(user_id)
        text    = msg.text or ""

        if text.lower() in ("/cancel", "إلغاء"):
            return_context = data.get("cancel_context")
            clear_state(user_id)
            bot.send_message(msg.chat.id, "✅ تم الإلغاء.")
            _restore_action_menu(bot, msg.chat.id, user_id, return_context,
                                 data.get("action_message_id"))
            return

        # ══ ADD ADMIN ══════════════════════════════════════════════════════════

        if state == "addadmin_id":
            if not text.strip().lstrip("-").isdigit():
                bot.send_message(msg.chat.id, "❌ أرسل user_id رقمي صحيح.")
                return
            target_id = int(text.strip())
            # Check if user exists in our DB
            user_doc = get_user(target_id)
            username = user_doc.get("username") if user_doc else None
            added = add_admin(target_id, username=username, added_by=user_id)
            clear_state(user_id)
            if added:
                bot.send_message(msg.chat.id, f"✅ تم إضافة `{target_id}` كأدمن.", parse_mode="Markdown")
            else:
                bot.send_message(msg.chat.id, f"⚠️ هذا المستخدم أدمن بالفعل.")

        # ══ REMOVE ADMIN ═══════════════════════════════════════════════════════

        elif state == "removeadmin_id":
            if not text.strip().lstrip("-").isdigit():
                bot.send_message(msg.chat.id, "❌ أرسل user_id رقمي صحيح.")
                return
            target_id = int(text.strip())
            if target_id == user_id:
                bot.send_message(msg.chat.id, "❌ لا تستطيع حذف نفسك.")
                return
            removed = remove_admin(target_id)
            clear_state(user_id)
            if removed:
                bot.send_message(msg.chat.id, f"✅ تم حذف `{target_id}` من الأدمنز.", parse_mode="Markdown")
            else:
                bot.send_message(msg.chat.id, "❌ هذا المستخدم ليس أدمن.")

        # ══ ADD PROGRAM ════════════════════════════════════════════════════════

        elif state == "add_prog_name":
            update_state_data(user_id, name=text)
            if data.get("category_id"):
                set_state(user_id, "add_prog_link64", data)
                _replace_prompt(bot, msg.chat.id, user_id, data,
                                "ملف 64bit؟ (أو /skip)")
            else:
                set_state(user_id, "add_prog_category", data)
                all_cats = _flat_categories()
                kb = categories_inline(all_cats, prefix="addprog_cat")
                _replace_prompt(bot, msg.chat.id, user_id, data, "اختر الفئة:", kb)

        elif state == "add_prog_link64":
            if text == "/skip":
                update_state_data(user_id, file_id_64=None)
            else:
                _, fid = _extract_link_or_file(msg)
                update_state_data(user_id, file_id_64=fid)
            set_state(user_id, "add_prog_link32", data)
            _replace_prompt(bot, msg.chat.id, user_id, data, "ملف 32bit؟ (أو /skip)")

        elif state == "add_prog_link32":
            if text == "/skip":
                update_state_data(user_id, file_id_32=None)
            else:
                _, fid = _extract_link_or_file(msg)
                update_state_data(user_id, file_id_32=fid)
            set_state(user_id, "add_prog_version", data)
            _replace_prompt(bot, msg.chat.id, user_id, data, "الإصدار؟ (أو /skip)")

        elif state == "add_prog_version":
            update_state_data(user_id, version=None if text == "/skip" else text)
            set_state(user_id, "add_prog_description", data)
            _replace_prompt(bot, msg.chat.id, user_id, data, "وصف مختصر؟ (أو /skip)")

        elif state == "add_prog_description":
            update_state_data(user_id, description=None if text == "/skip" else text)
            d = get_state_data(user_id)
            _save_new_program(bot, msg.chat.id, user_id, d)

        # ══ ADD CATEGORY ═══════════════════════════════════════════════════════

        elif state == "add_cat_name":
            name = text
            parent_id = data.get("parent_id")
            insert_category(name, parent_id)
            prompt_message_id = data.get("prompt_message_id")
            action_message_id = data.get("action_message_id")
            clear_state(user_id)
            confirmation = f"✅ تمت إضافة الفئة: *{name}*"
            if prompt_message_id:
                bot.edit_message_text(
                    confirmation,
                    msg.chat.id,
                    prompt_message_id,
                    parse_mode="Markdown",
                    reply_markup=None,
                )
            else:
                bot.send_message(msg.chat.id, confirmation, parse_mode="Markdown")
            if action_message_id:
                try:
                    bot.delete_message(msg.chat.id, action_message_id)
                except Exception:
                    pass
            _restore_action_menu(bot, msg.chat.id, user_id, data.get("return_context"))

        elif state == "edit_category_description":
            category_id = data["category_id"]
            update_category(category_id, description=text)
            clear_state(user_id)
            bot.send_message(msg.chat.id, "✅ تم تحديث وصف الفئة.")
            _restore_action_menu(bot, msg.chat.id, user_id,
                                 data.get("return_context"), data.get("action_message_id"))

        # ══ EDIT PROGRAM ═══════════════════════════════════════════════════════

        elif state == "edit_prog_search":
            results = search_software(text)
            if not results:
                bot.send_message(msg.chat.id, "❌ لم أجد هذا البرنامج.")
                clear_state(user_id)
                return
            sw = results[0]
            update_state_data(user_id, sw_id=str(sw["_id"]))
            set_state(user_id, "edit_prog_field", data)
            bot.send_message(msg.chat.id,
                             f"وجدت: *{sw['name']}*\nأي حقل تريد تعديله؟",
                             parse_mode="Markdown",
                             reply_markup=edit_fields_inline(str(sw["_id"])))

        elif state == "edit_prog_value":
            field = data.get("field")
            sw_id = data.get("sw_id")
            if field in ("link_64", "link_32"):
                clear_state(user_id)
                bot.send_message(msg.chat.id, "❌ روابط التحميل لم تعد مدعومة.")
                return
            if msg.content_type in ("document", "photo", "video", "audio"):
                _, fid = _extract_link_or_file(msg)
                update_software(sw_id, **{field: fid})
            else:
                update_software(sw_id, **{field: text})
            clear_state(user_id)
            bot.send_message(msg.chat.id, f"✅ تم تحديث *{field}*.", parse_mode="Markdown")
            _restore_action_menu(bot, msg.chat.id, user_id, data.get("return_context"),
                                 data.get("action_message_id"))

        # ══ ADD PROGRAM FILE ═════════════════════════════════════════════════

        elif state == "add_program_file":
            if msg.content_type not in ("document", "photo", "video", "audio"):
                bot.send_message(msg.chat.id, "❌ أرسل ملفاً، وليس نصاً.")
                return
            _, file_id = _extract_link_or_file(msg)
            if not file_id:
                bot.send_message(msg.chat.id, "❌ لم أتمكن من قراءة الملف. أرسله مرة أخرى.")
                return
            arch = data["arch"]
            add_software_file(data["sw_id"], arch, file_id)
            clear_state(user_id)
            bot.send_message(
                msg.chat.id,
                f"✅ تمت إضافة ملف {arch}bit للبرنامج *{data['name']}*.",
                parse_mode="Markdown",
            )
            _restore_action_menu(bot, msg.chat.id, user_id, data.get("return_context"),
                                 data.get("action_message_id"))

        # ══ DELETE PROGRAM ══════════════════════════════════════════════════════

        elif state == "del_prog_search":
            results = search_software(text)
            if not results:
                bot.send_message(msg.chat.id, "❌ لم أجد هذا البرنامج.")
                clear_state(user_id)
                return
            sw = results[0]
            set_state(user_id, "del_prog_confirm", {"sw_id": str(sw["_id"]), "name": sw["name"]})
            bot.send_message(msg.chat.id,
                             f"هل تريد حذف *{sw['name']}*؟",
                             parse_mode="Markdown",
                             reply_markup=confirm_inline("delprog", str(sw["_id"])))

        # ══ DELETE CATEGORY ═════════════════════════════════════════════════════

        elif state == "del_cat_search":
            cat = get_category_by_name(text)
            if not cat:
                bot.send_message(msg.chat.id, "❌ لم أجد هذه الفئة.")
                clear_state(user_id)
                return
            set_state(user_id, "del_cat_confirm", {"cat_id": str(cat["_id"]), "name": cat["name"]})
            bot.send_message(msg.chat.id,
                             f"هل تريد حذف فئة *{cat['name']}* وكل برامجها؟",
                             parse_mode="Markdown",
                             reply_markup=confirm_inline("delcat", str(cat["_id"])))

        # ══ BROADCAST ═══════════════════════════════════════════════════════════

        elif state == "broadcast_message":
            set_state(user_id, "broadcast_confirm", {
                "source_chat_id": msg.chat.id,
                "source_message_id": msg.message_id,
            })
            bot.send_message(msg.chat.id,
                             "سيتم إرسال هذه الرسالة إلى جميع المستخدمين.\n\nتأكيد؟",
                             reply_markup=confirm_inline("broadcast", "all"))


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _flat_categories():
    result = []
    for root in get_root_categories():
        result.append(root)
        result.extend(get_subcategories(root["_id"]))
    return result


def _replace_prompt(bot, chat_id, user_id, data, text, reply_markup=None):
    previous_id = data.get("prompt_message_id")
    if previous_id:
        try:
            bot.delete_message(chat_id, previous_id)
        except Exception:
            pass
    prompt = bot.send_message(
        chat_id,
        text,
        reply_markup=reply_markup or cancel_inline(),
    )
    update_state_data(user_id, prompt_message_id=prompt.message_id)


def _extract_link_or_file(msg):
    link = None
    fid  = None
    if msg.text and (msg.text.startswith("http") or msg.text.startswith("t.me")):
        link = msg.text.strip()
    elif msg.document:
        fid = msg.document.file_id
    elif msg.photo:
        fid = msg.photo[-1].file_id
    elif msg.video:
        fid = msg.video.file_id
    elif msg.audio:
        fid = msg.audio.file_id
    else:
        link = msg.text.strip() if msg.text else None
    return link, fid


def _save_new_program(bot, chat_id, user_id, d):
    insert_software(
        name=d["name"],
        category_id=d["category_id"],
        file_id_64=d.get("file_id_64"),
        file_id_32=d.get("file_id_32"),
        version=d.get("version"),
        description=d.get("description"),
    )
    prompt_message_id = d.get("prompt_message_id")
    clear_state(user_id)
    if prompt_message_id:
        try:
            bot.delete_message(chat_id, prompt_message_id)
        except Exception:
            pass
    bot.send_message(chat_id, f"✅ تمت إضافة *{d['name']}* بنجاح! 🎉", parse_mode="Markdown")
    _restore_action_menu(bot, chat_id, user_id, d.get("return_context"),
                         d.get("action_message_id"))


def _restore_action_menu(bot, chat_id, user_id, context, message_id=None):
    if not context:
        return

    if message_id:
        try:
            bot.delete_message(chat_id, message_id)
        except Exception:
            pass

    from callbacks.navigation import _show_category, _show_root

    if context.get("type") == "root":
        _show_root(bot, chat_id, user_id)
    elif context.get("type") == "category":
        category_id = context.get("cat_id")
        if category_id:
            _show_category(bot, chat_id, user_id, category_id)
        else:
            _show_root(bot, chat_id, user_id)
    elif context.get("type") == "program":
        from db.database import get_software
        from utils.helpers import format_software_info
        from utils.keyboards import download_keyboard

        program_id = context.get("sw_id")
        program = get_software(program_id) if program_id else None
        if program:
            text = format_software_info(program)
            markup = download_keyboard(program_id, program, show_delete=is_admin(user_id))
            bot.send_message(chat_id, text, parse_mode="Markdown", reply_markup=markup)
        else:
            category_id = context.get("category_id")
            if category_id:
                _show_category(bot, chat_id, user_id, category_id)
            else:
                _show_root(bot, chat_id, user_id)
    elif context.get("type") == "program_editor":
        from db.database import get_software
        from utils.keyboards import program_edit_inline

        program_id = context.get("sw_id")
        if get_software(program_id):
            program = get_software(program_id)
            from utils.helpers import format_software_info
            if program:
                bot.send_message(chat_id, format_software_info(program),
                                 parse_mode="Markdown",
                                 reply_markup=program_edit_inline(program_id))
