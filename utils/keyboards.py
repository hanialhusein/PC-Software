from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup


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

def categories_keyboard(categories, show_back=True, show_home=True):
    kb = InlineKeyboardMarkup()
    for cat in categories:
        kb.row(InlineKeyboardButton(cat["name"], callback_data=f"cat:{cat['_id']}"))
    kb = _add_nav_row(kb, show_back, show_home)
    return kb

# ── Program list ──────────────────────────────────────────────────────────────

def programs_keyboard(programs, subcategories=None, show_back=True, show_home=True):
    kb = InlineKeyboardMarkup()
    if subcategories:
        for sub in subcategories:
            kb.row(InlineKeyboardButton(f"📂 {sub['name']}", callback_data=f"cat:{sub['_id']}"))
    for sw in programs:
        kb.row(InlineKeyboardButton(sw["name"], callback_data=f"prog:{sw['_id']}"))
    kb = _add_nav_row(kb, show_back, show_home)
    return kb

# ── Program download — shows both 64bit and 32bit independently ───────────────

def download_keyboard(sw_id, sw):
    kb = InlineKeyboardMarkup()

    link_64 = sw.get("link_64")
    fid_64  = sw.get("file_id_64")
    link_32 = sw.get("link_32")
    fid_32  = sw.get("file_id_32")

    if link_64:
        kb.row(InlineKeyboardButton("⬇️ تحميل 64bit", url=link_64))
    if fid_64:
        kb.row(InlineKeyboardButton("📁 ملف 64bit", callback_data=f"send_file:{sw_id}:64"))
    if link_32:
        kb.row(InlineKeyboardButton("⬇️ تحميل 32bit", url=link_32))
    if fid_32:
        kb.row(InlineKeyboardButton("📁 ملف 32bit", callback_data=f"send_file:{sw_id}:32"))

    if not link_64 and not fid_64 and not link_32 and not fid_32:
        kb.row(InlineKeyboardButton("⚠️ الرابط غير متوفر", callback_data="no_link"))

    kb.row(
        InlineKeyboardButton("🔙 رجوع", callback_data="back"),
        InlineKeyboardButton("🏠 الرئيسية", callback_data="home"),
    )
    return kb

# ── Admin: flat category picker ───────────────────────────────────────────────

def categories_inline(categories, prefix="addprog_cat"):
    kb = InlineKeyboardMarkup()
    for cat in categories:
        kb.row(InlineKeyboardButton(cat["name"], callback_data=f"{prefix}:{cat['_id']}"))
    kb.row(InlineKeyboardButton("❌ إلغاء", callback_data="cancel_action"))
    return kb

# ── Admin: confirm ────────────────────────────────────────────────────────────

def confirm_inline(action, target_id):
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("✅ نعم", callback_data=f"confirm_{action}:{target_id}"),
        InlineKeyboardButton("❌ لا",  callback_data="cancel_action"),
    )
    return kb

# ── Admin: edit fields ────────────────────────────────────────────────────────

def edit_fields_inline(sw_id):
    kb = InlineKeyboardMarkup()
    fields = [
        ("الاسم",      "name"),
        ("رابط 64bit", "link_64"),
        ("رابط 32bit", "link_32"),
        ("الإصدار",    "version"),
        ("الوصف",      "description"),
        ("الفئة",      "category_id"),
    ]
    for label, field in fields:
        kb.row(InlineKeyboardButton(label, callback_data=f"edit_field:{sw_id}:{field}"))
    kb.row(InlineKeyboardButton("❌ إلغاء", callback_data="cancel_action"))
    return kb

# ── Admin: simple inline (for type pickers) ───────────────────────────────────

def simple_inline(options):
    kb = InlineKeyboardMarkup()
    for label, cb in options:
        kb.row(InlineKeyboardButton(label, callback_data=cb))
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
