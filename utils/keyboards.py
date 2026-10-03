from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup


def _file_ids(sw, arch):
    value = sw.get(f"file_id_{arch}")
    if not value:
        return []
    return value if isinstance(value, list) else [value]


def _add_two_column_rows(kb, buttons):
    for index in range(0, len(buttons), 2):
        kb.row(*buttons[index:index + 2])


def list_keyboard(options, nav_back=True, nav_main=True, cols=2):
    """Create a simple reply keyboard for menu-style choices.

    Example:
        list_keyboard(["رئيسية", "فرعية"], nav_back=False, nav_main=False, cols=2)
    """
    kb = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=False)

    row = []
    for idx, label in enumerate(options):
        row.append(label)
        if len(row) == cols or idx == len(options) - 1:
            kb.row(*row)
            row = []

    nav = []
    if nav_back:
        nav.append("🔙 رجوع")
    if nav_main:
        nav.append("🏠 الرئيسية")
    if nav:
        kb.row(*nav)

    return kb


# ── Category list ─────────────────────────────────────────────────────────────

def categories_keyboard(categories, show_back=True, show_home=True,
                        add_category_callback=None, delete_category_callback=None,
                        add_program_callback=None, edit_description_callback=None,
                        edit_category_callback=None):
    kb = InlineKeyboardMarkup()
    _add_two_column_rows(kb, [
        InlineKeyboardButton(cat["name"], callback_data=f"cat:{cat['_id']}")
        for cat in categories
    ])
    category_actions = []
    if edit_category_callback:
        category_actions.append(InlineKeyboardButton(
            "✏️ تعديل", callback_data=edit_category_callback, style="primary"
        ))
    else:
        if add_category_callback:
            category_actions.append(InlineKeyboardButton("➕ إضافة فئة", callback_data=add_category_callback))
        if delete_category_callback:
            category_actions.append(InlineKeyboardButton("🗑️ حذف فئة", callback_data=delete_category_callback))
        if add_program_callback:
            category_actions.append(InlineKeyboardButton("➕ إضافة برنامج", callback_data=add_program_callback))
        if edit_description_callback:
            category_actions.append(InlineKeyboardButton(
                "✏️ تعديل الوصف", callback_data=edit_description_callback, style="primary"
            ))
    if category_actions:
        _add_two_column_rows(kb, category_actions)
    kb = _add_nav_row(kb, show_back, show_home)
    return kb

# ── Program list ──────────────────────────────────────────────────────────────

def programs_keyboard(programs, subcategories=None, show_back=True, show_home=True,
                      add_category_callback=None, delete_category_callback=None,
                      add_program_callback=None, delete_program_callback=None,
                      edit_description_callback=None, edit_category_callback=None):
    kb = InlineKeyboardMarkup()
    category_buttons = []
    if subcategories:
        category_buttons.extend(
            InlineKeyboardButton(f"📂 {sub['name']}", callback_data=f"cat:{sub['_id']}")
            for sub in subcategories
        )
    category_buttons.extend(
        InlineKeyboardButton(sw["name"], callback_data=f"prog:{sw['_id']}")
        for sw in programs
    )
    _add_two_column_rows(kb, category_buttons)
    category_actions = []
    if edit_category_callback:
        category_actions.append(InlineKeyboardButton(
            "✏️ تعديل", callback_data=edit_category_callback, style="primary"
        ))
    else:
        if add_category_callback:
            category_actions.append(InlineKeyboardButton("➕ إضافة فئة", callback_data=add_category_callback))
        if delete_category_callback:
            category_actions.append(InlineKeyboardButton("🗑️ حذف فئة", callback_data=delete_category_callback))
        if add_program_callback:
            category_actions.append(InlineKeyboardButton("➕ إضافة برنامج", callback_data=add_program_callback))
        if delete_program_callback:
            category_actions.append(InlineKeyboardButton("🗑️ حذف برنامج", callback_data=delete_program_callback))
        if edit_description_callback:
            category_actions.append(InlineKeyboardButton(
                "✏️ تعديل الوصف", callback_data=edit_description_callback, style="primary"
            ))
    if category_actions:
        _add_two_column_rows(kb, category_actions)
    kb = _add_nav_row(kb, show_back, show_home)
    return kb


def search_results_keyboard(programs):
    kb = InlineKeyboardMarkup()
    _add_two_column_rows(kb, [
        InlineKeyboardButton(
            program["name"], callback_data=f"search_prog:{program['_id']}"
        )
        for program in programs
    ])
    kb.row(InlineKeyboardButton("🏠 الرئيسية", callback_data="home"))
    return kb


def category_edit_inline(cat_id):
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("➕ إضافة فئة", callback_data=f"add_category_menu:{cat_id}"),
        InlineKeyboardButton("🗑️ حذف فئة", callback_data=f"delete_category_menu:{cat_id}"),
    )
    kb.row(
        InlineKeyboardButton("➕ إضافة برنامج", callback_data=f"add_program_menu:{cat_id}"),
        InlineKeyboardButton("🗑️ حذف برنامج", callback_data=f"delete_program_menu:{cat_id}"),
    )
    kb.row(InlineKeyboardButton(
        "✏️ تعديل الوصف",
        callback_data=f"edit_category_description:{cat_id}",
        style="primary",
    ))
    kb.row(InlineKeyboardButton("🔙 رجوع", callback_data=f"category_back:{cat_id}"))
    return kb


def root_edit_inline():
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("➕ إضافة فئة", callback_data="add_category_menu:root"),
        InlineKeyboardButton("🗑️ حذف فئة", callback_data="delete_category_menu:root"),
    )
    kb.row(InlineKeyboardButton("🔙 رجوع", callback_data="root_edit_back"))
    return kb

# ── Program download — shows both 64bit and 32bit independently ───────────────

def download_keyboard(sw_id, sw, show_delete=False, back_callback="back"):
    kb = InlineKeyboardMarkup()

    fid_64  = _file_ids(sw, "64")
    fid_32  = _file_ids(sw, "32")

    download_buttons = []
    if fid_64:
        download_buttons.append(InlineKeyboardButton(
            "⬇️ تنزيل 64bit",
            callback_data=f"send_file:{sw_id}:64",
            style="success",
        ))
    if fid_32:
        download_buttons.append(InlineKeyboardButton(
            "⬇️ تنزيل 32bit",
            callback_data=f"send_file:{sw_id}:32",
            style="success",
        ))
    _add_two_column_rows(kb, download_buttons)

    if not fid_64 and not fid_32:
        kb.row(InlineKeyboardButton("⚠️ الرابط غير متوفر", callback_data="no_link"))

    if show_delete:
        kb.row(InlineKeyboardButton(
            "✏️ تعديل البرنامج", callback_data=f"edit_program:{sw_id}", style="primary"
        ))

    kb.row(
        InlineKeyboardButton("🔙 رجوع", callback_data=back_callback),
        InlineKeyboardButton("🏠 الرئيسية", callback_data="home"),
    )
    return kb


def program_edit_inline(sw_id):
    kb = InlineKeyboardMarkup()
    fields = [
        ("الاسم", "name"),
        ("الإصدار", "version"),
        ("الوصف", "description"),
        ("الفئة", "category_id"),
    ]
    _add_two_column_rows(kb, [
        InlineKeyboardButton(label, callback_data=f"edit_field:{sw_id}:{field}")
        for label, field in fields
    ])
    kb.row(
        InlineKeyboardButton("📤 إضافة ملف 64bit", callback_data=f"add_file:{sw_id}:64"),
        InlineKeyboardButton("📤 إضافة ملف 32bit", callback_data=f"add_file:{sw_id}:32"),
    )
    kb.row(InlineKeyboardButton("🗑️ حذف ملف", callback_data=f"delete_file_menu:{sw_id}"))
    kb.row(InlineKeyboardButton("🗑️ حذف البرنامج", callback_data=f"delete_prog:{sw_id}"))
    kb.row(InlineKeyboardButton("🔙 رجوع", callback_data=f"program_back:{sw_id}"))
    return kb


# ── Admin: flat category picker ───────────────────────────────────────────────

def categories_inline(categories, prefix="addprog_cat"):
    kb = InlineKeyboardMarkup()
    _add_two_column_rows(kb, [
        InlineKeyboardButton(cat["name"], callback_data=f"{prefix}:{cat['_id']}")
        for cat in categories
    ])
    kb.row(InlineKeyboardButton("❌ إلغاء", callback_data="cancel_action", style="danger"))
    return kb


def programs_inline(programs, prefix="delete_program_select"):
    kb = InlineKeyboardMarkup()
    _add_two_column_rows(kb, [
        InlineKeyboardButton(program["name"], callback_data=f"{prefix}:{program['_id']}")
        for program in programs
    ])
    kb.row(InlineKeyboardButton("❌ إلغاء", callback_data="cancel_action", style="danger"))
    return kb

# ── Admin: confirm ────────────────────────────────────────────────────────────

def confirm_inline(action, target_id):
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("✅ نعم", callback_data=f"confirm_{action}:{target_id}"),
        InlineKeyboardButton("❌ لا",  callback_data="cancel_action", style="danger"),
    )
    return kb


def cancel_inline():
    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton("❌ إلغاء", callback_data="cancel_action", style="danger"))
    return kb

# ── Admin: edit fields ────────────────────────────────────────────────────────

def edit_fields_inline(sw_id):
    kb = InlineKeyboardMarkup()
    fields = [
        ("الاسم",      "name"),
        ("الإصدار",    "version"),
        ("الوصف",      "description"),
        ("الفئة",      "category_id"),
    ]
    for label, field in fields:
        kb.row(InlineKeyboardButton(label, callback_data=f"edit_field:{sw_id}:{field}"))
    kb.row(InlineKeyboardButton("❌ إلغاء", callback_data="cancel_action", style="danger"))
    return kb

# ── Admin: simple inline (for type pickers) ───────────────────────────────────

def simple_inline(options):
    kb = InlineKeyboardMarkup()
    _add_two_column_rows(kb, [
        InlineKeyboardButton(label, callback_data=cb)
        for label, cb in options
    ])
    return kb

# ── Internal ──────────────────────────────────────────────────────────────────

def _add_nav_row(kb, show_back, show_home):
    nav = []
    if show_back:
        nav.append(InlineKeyboardButton("🔙 رجوع", callback_data="back"))
    if show_home:
        nav.append(InlineKeyboardButton("🏠 الرئيسية", callback_data="home"))
    if nav:
        kb.row(*nav)
    return kb
