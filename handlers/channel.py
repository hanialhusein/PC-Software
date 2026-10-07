import re

from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from db.database import get_channel, set_channel, remove_channel
from utils.helpers import is_admin
from utils.state_manager import set_state, get_state, get_state_data, clear_state
from utils.subscription import reset_cache

STATE = "channel_add"

INSTRUCTIONS = (
    "📢 *قناة الاشتراك الإجباري*\n\n"
    "لإضافة قناة يجب على المستخدمين الاشتراك فيها قبل استخدام البوت:\n\n"
    "1️⃣ افتح القناة ← الإدارة ← المشرفون ← إضافة مشرف\n"
    "2️⃣ ابحث عن البوت وأضفه كـ *مشرف (Admin)*\n"
    "   _(الصلاحيات الافتراضية كافية، لكن يجب أن يكون مشرفاً)_\n"
    "3️⃣ اضغط الزر بالأسفل وأرسل القناة\n"
)

ASK = (
    "📢 *أرسل القناة* بإحدى الطرق التالية:\n\n"
    "• المعرف: `@channel_username`\n"
    "• الرابط: `https://t.me/channel_username`\n"
    "• أو أعد توجيه (Forward) أي رسالة من القناة\n"
    "• أو المعرف الرقمي: `-100xxxxxxxxxx`\n\n"
    "⚠️ تأكد أن البوت مشرف في القناة."
)

_USERNAME_RE = re.compile(r"^@?([A-Za-z][A-Za-z0-9_]{3,31})$")


def _channel_label(ch):
    name = ch.get("title") or "بدون اسم"
    ref = f"@{ch['username']}" if ch.get("username") else str(ch["chat_id"])
    return f"{name} ({ref})"


def _main_view():
    ch = get_channel()
    kb = InlineKeyboardMarkup()
    if ch:
        text = INSTRUCTIONS + f"\n✅ *القناة الحالية:* {_md_escape(_channel_label(ch))}"
        kb.row(
            InlineKeyboardButton("✏️ تعديل القناة", callback_data="channel:add"),
            InlineKeyboardButton("🗑️ حذف القناة", callback_data="channel:remove"),
        )
    else:
        text = INSTRUCTIONS + "\n⚠️ لا توجد قناة محددة — الاشتراك الإجباري غير مفعّل."
        kb.row(InlineKeyboardButton("➕ إضافة قناة", callback_data="channel:add"))
    return text, kb


def _md_escape(s):
    for ch in ("_", "*", "`", "["):
        s = s.replace(ch, "\\" + ch)
    return s


def _cancel_kb():
    kb = InlineKeyboardMarkup()
    kb.row(InlineKeyboardButton("❌ إلغاء", callback_data="channel:cancel"))
    return kb


def _parse_channel_ref(msg):
    """Return (chat_ref, error). chat_ref is an int id or '@username'."""
    origin = getattr(msg, "forward_origin", None)
    fwd_chat = getattr(origin, "chat", None) if origin else None
    fwd_chat = fwd_chat or getattr(msg, "forward_from_chat", None)
    if fwd_chat is not None:
        return fwd_chat.id, None

    text = (msg.text or "").strip()
    if not text:
        return None, "❌ أرسل معرف القناة أو رابطها أو أعد توجيه رسالة منها."

    if re.fullmatch(r"-100\d{5,}", text):
        return int(text), None

    m = re.match(r"^(?:https?://)?(?:t|telegram)\.me/(.+)$", text, re.I)
    if m:
        parts = m.group(1).split("?")[0].strip("/").split("/")
        first = parts[0]
        if first == "c" and len(parts) > 1 and parts[1].isdigit():
            return int("-100" + parts[1]), None          # message link of a private channel
        if first.startswith("+") or first.lower() == "joinchat":
            return None, ("❌ روابط الدعوة الخاصة لا تكشف معرف القناة.\n"
                          "أعد توجيه رسالة من القناة، أو أرسل معرفها الرقمي.")
        text = first

    m = _USERNAME_RE.match(text)
    if m:
        return "@" + m.group(1), None
    return None, "❌ صيغة غير صحيحة. أرسل @username أو رابط القناة أو أعد توجيه رسالة منها."


def _delete_quiet(bot, chat_id, message_id):
    try:
        bot.delete_message(chat_id, message_id)
    except Exception:
        pass


def register(bot):

    # ── /channel ──────────────────────────────────────────────────────────────

    @bot.message_handler(commands=["channel"])
    def channel_cmd(msg):
        if not is_admin(msg.from_user.id):
            bot.send_message(msg.chat.id, "⛔ غير مصرح.")
            return
        clear_state(msg.from_user.id)
        text, kb = _main_view()
        bot.send_message(msg.chat.id, text, parse_mode="Markdown", reply_markup=kb)

    # ── Buttons ───────────────────────────────────────────────────────────────

    @bot.callback_query_handler(func=lambda c: c.data.startswith("channel:"))
    def channel_buttons(call):
        user_id, chat_id = call.from_user.id, call.message.chat.id
        if not is_admin(user_id):
            bot.answer_callback_query(call.id, "⛔ غير مصرح.", show_alert=True)
            return
        action = call.data.split(":", 1)[1]

        if action == "add":                       # Add and Edit share the same flow
            set_state(user_id, STATE, {"prompt_message_id": call.message.message_id})
            bot.edit_message_text(ASK, chat_id, call.message.message_id,
                                  parse_mode="Markdown", reply_markup=_cancel_kb())

        elif action == "cancel":
            clear_state(user_id)
            _delete_quiet(bot, chat_id, call.message.message_id)

        elif action == "remove":
            removed = remove_channel()
            reset_cache()
            bot.edit_message_text(
                "🗑️ تم حذف القناة. لم يعد الاشتراك الإجباري مفعّلاً." if removed
                else "⚠️ لا توجد قناة محددة.",
                chat_id, call.message.message_id,
            )
        bot.answer_callback_query(call.id)

    # ── Receiving the channel ─────────────────────────────────────────────────

    def _awaiting_channel(m):
        if not is_admin(m.from_user.id) or get_state(m.from_user.id) != STATE:
            return False
        # let other commands (/start, /admin, ...) through; only /cancel is ours
        text = m.text or ""
        return not text.startswith("/") or text.split()[0].split("@")[0] == "/cancel"

    @bot.message_handler(
        func=_awaiting_channel,
        content_types=["text", "photo", "video", "document", "audio", "voice",
                       "animation", "sticker", "poll"],
    )
    def channel_received(msg):
        user_id, chat_id = msg.from_user.id, msg.chat.id
        prompt_id = get_state_data(user_id).get("prompt_message_id")

        def fail(text):
            if prompt_id:
                try:
                    bot.edit_message_text(text + "\n\n" + ASK, chat_id, prompt_id,
                                          parse_mode="Markdown", reply_markup=_cancel_kb())
                    return
                except Exception:
                    pass
            bot.send_message(chat_id, text, reply_markup=_cancel_kb())

        if (msg.text or "").startswith("/cancel"):
            clear_state(user_id)
            if prompt_id:
                _delete_quiet(bot, chat_id, prompt_id)
            return

        ref, err = _parse_channel_ref(msg)
        if err:
            return fail(err)

        try:
            chat = bot.get_chat(ref)
        except Exception:
            return fail("❌ لم أجد هذه القناة. تأكد من المعرف وأن البوت مضاف إليها.")
        if chat.type not in ("channel", "supergroup"):
            return fail("❌ هذه ليست قناة.")

        try:
            me = bot.get_me()
            member = bot.get_chat_member(chat.id, me.id)
            is_bot_admin = member.status in ("administrator", "creator")
        except Exception:
            is_bot_admin = False
        if not is_bot_admin:
            return fail("❌ البوت ليس مشرفاً في هذه القناة. أضفه كمشرف ثم أعد الإرسال.")

        link = f"https://t.me/{chat.username}" if chat.username else None
        if not link:
            try:
                link = bot.export_chat_invite_link(chat.id)
            except Exception:
                link = getattr(chat, "invite_link", None)

        was_set = get_channel() is not None
        set_channel(chat.id, title=chat.title, username=chat.username,
                    link=link, added_by=user_id)
        reset_cache()
        clear_state(user_id)

        if prompt_id:
            _delete_quiet(bot, chat_id, prompt_id)
        note = "" if link else (
            "\n\n⚠️ لا يوجد رابط انضمام لهذه القناة (قناة خاصة والبوت لا يملك صلاحية "
            "دعوة المستخدمين)، لن يظهر زر الاشتراك للمستخدمين."
        )
        bot.send_message(
            chat_id,
            f"✅ تم {'تحديث' if was_set else 'إضافة'} القناة: {_channel_label({'title': chat.title, 'username': chat.username, 'chat_id': chat.id})}\n"
            f"الاشتراك الإجباري مفعّل الآن.{note}",
        )
