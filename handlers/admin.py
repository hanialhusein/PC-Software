from db.database import (
    is_admin, add_admin, remove_admin, get_all_admins,
    get_root_categories, get_subcategories, get_category_by_name,
    get_software_by_name, search_software, get_all_user_ids,
    insert_category, insert_software, update_software, delete_software,
    delete_category, count_users, get_all_software, get_user
)
from utils.state_manager import (
    set_state, get_state, get_state_data, update_state_data, clear_state
)
from utils.keyboards import (
    categories_inline, confirm_inline, edit_fields_inline, simple_inline,
    list_keyboard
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
            "/add — إضافة برنامج\n"
            "/addcat — إضافة فئة\n"
            "/edit — تعديل برنامج\n"
            "/delprog — حذف برنامج\n"
            "/delcat — حذف فئة\n"
            "/listcats — عرض الفئات\n"
            "/listprogs — عرض كل البرامج\n\n"
            "*إدارة الأدمنز:*\n"
            "/addadmin — إضافة أدمن\n"
            "/removeadmin — حذف أدمن\n"
            "/listadmins — عرض الأدمنز\n\n"
            "*المستخدمون:*\n"
            "/broadcast — رسالة جماعية\n"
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

    # ── /add ──────────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["add"])
    def add_prog_start(msg):
        if not _admin_only(bot, msg): return
        set_state(msg.from_user.id, "add_prog_name")
        bot.send_message(msg.chat.id, "➕ *إضافة برنامج جديد*\n\nاسم البرنامج؟", parse_mode="Markdown")

    # ── /addcat ───────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["addcat"])
    def add_cat_start(msg):
        if not _admin_only(bot, msg): return
        set_state(msg.from_user.id, "add_cat_type")
        kb = list_keyboard(["رئيسية", "فرعية"], nav_back=False, nav_main=False, cols=2)
        bot.send_message(msg.chat.id, "➕ *إضافة فئة*\n\nرئيسية أم فرعية؟",
                         parse_mode="Markdown", reply_markup=kb)

    # ── /edit ─────────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["edit"])
    def edit_prog_start(msg):
        if not _admin_only(bot, msg): return
        set_state(msg.from_user.id, "edit_prog_search")
        bot.send_message(msg.chat.id, "✏️ *تعديل برنامج*\n\nاكتب اسم البرنامج:", parse_mode="Markdown")

    # ── /delprog ──────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["delprog"])
    def del_prog_start(msg):
        if not _admin_only(bot, msg): return
        set_state(msg.from_user.id, "del_prog_search")
        bot.send_message(msg.chat.id, "🗑️ *حذف برنامج*\n\nاكتب اسم البرنامج:", parse_mode="Markdown")

    # ── /delcat ───────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["delcat"])
    def del_cat_start(msg):
        if not _admin_only(bot, msg): return
        set_state(msg.from_user.id, "del_cat_search")
        bot.send_message(msg.chat.id, "🗑️ *حذف فئة*\n\nاكتب اسم الفئة:", parse_mode="Markdown")

    # ── /broadcast ────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["broadcast"])
    def broadcast_start(msg):
        if not _admin_only(bot, msg): return
        set_state(msg.from_user.id, "broadcast_text")
        bot.send_message(msg.chat.id, "📢 *رسالة جماعية*\n\nاكتب الرسالة:", parse_mode="Markdown")

    # ─────────────────────────────────────────────────────────────────────────
    # UNIVERSAL FSM HANDLER
    # ─────────────────────────────────────────────────────────────────────────

    @bot.message_handler(
        func=lambda m: is_admin(m.from_user.id) and get_state(m.from_user.id) is not None,
        content_types=["text", "document", "photo", "video", "audio"]
    )
    def fsm_handler(msg):
        user_id = msg.from_user.id
        state   = get_state(user_id)
        data    = get_state_data(user_id)
        text    = msg.text or ""

        if text.lower() in ("/cancel", "إلغاء"):
            clear_state(user_id)
            bot.send_message(msg.chat.id, "✅ تم الإلغاء.")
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
            set_state(user_id, "add_prog_category", data)
            all_cats = _flat_categories()
            kb = categories_inline(all_cats, prefix="addprog_cat")
            bot.send_message(msg.chat.id, "اختر الفئة:", reply_markup=kb)

        elif state == "add_prog_link64":
            link, fid = _extract_link_or_file(msg)
            update_state_data(user_id, link_64=link, file_id_64=fid)
            set_state(user_id, "add_prog_link32", data)
            bot.send_message(msg.chat.id, "رابط أو ملف 32bit؟ (أو /skip)")

        elif state == "add_prog_link32":
            if text == "/skip":
                update_state_data(user_id, link_32=None, file_id_32=None)
            else:
                link, fid = _extract_link_or_file(msg)
                update_state_data(user_id, link_32=link, file_id_32=fid)
            set_state(user_id, "add_prog_version", data)
            bot.send_message(msg.chat.id, "الإصدار؟ (أو /skip)")

        elif state == "add_prog_version":
            update_state_data(user_id, version=None if text == "/skip" else text)
            set_state(user_id, "add_prog_description", data)
            bot.send_message(msg.chat.id, "وصف مختصر؟ (أو /skip)")

        elif state == "add_prog_description":
            update_state_data(user_id, description=None if text == "/skip" else text)
            d = get_state_data(user_id)
            _save_new_program(bot, msg.chat.id, user_id, d)

        # ══ ADD CATEGORY ═══════════════════════════════════════════════════════

        elif state == "add_cat_name":
            name = text
            parent_id = data.get("parent_id")
            insert_category(name, parent_id)
            clear_state(user_id)
            bot.send_message(msg.chat.id, f"✅ تمت إضافة الفئة: *{name}*", parse_mode="Markdown")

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
            if msg.content_type in ("document", "photo", "video", "audio"):
                _, fid = _extract_link_or_file(msg)
                update_software(sw_id, **{field: fid})
            else:
                update_software(sw_id, **{field: text})
            clear_state(user_id)
            bot.send_message(msg.chat.id, f"✅ تم تحديث *{field}*.", parse_mode="Markdown")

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

        elif state == "broadcast_text":
            update_state_data(user_id, text=text)
            set_state(user_id, "broadcast_confirm", data)
            bot.send_message(msg.chat.id,
                             f"سيتم إرسال:\n\n{text}\n\nتأكيد؟",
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
        link_64=d.get("link_64"),
        link_32=d.get("link_32"),
        file_id_64=d.get("file_id_64"),
        file_id_32=d.get("file_id_32"),
        version=d.get("version"),
        description=d.get("description"),
    )
    clear_state(user_id)
    bot.send_message(chat_id, f"✅ تمت إضافة *{d['name']}* بنجاح! 🎉", parse_mode="Markdown")
