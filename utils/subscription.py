"""Force-subscribe gate.

Users must be members of the channel stored in the `channels` collection
(managed by admins with /channel) before they can interact with the bot.
No channel stored = gate disabled.

The bot MUST be an administrator of the channel, otherwise Telegram will not let it
check membership. If the check itself fails (bot removed/demoted, channel deleted...),
the gate fails OPEN and logs the error, so a broken channel never locks everyone out.
"""
import time

from telebot import BaseMiddleware, CancelUpdate
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from db.database import get_channel

CHECK_CALLBACK = "check_sub"
_MEMBER_STATUSES = {"creator", "administrator", "member"}
_CACHE_TTL = 60  # seconds a positive result is trusted (saves API calls on every click)
_cache = {}      # user_id -> expiry timestamp

PROMPT = (
    "🔒 للتفاعل مع البوت يجب عليك الاشتراك في قناتنا أولاً.\n\n"
    "1️⃣ اضغط «📢 اشترك في القناة»\n"
    "2️⃣ ثم ارجع واضغط «✅ تحقّقت من الاشتراك»"
)
NOT_YET = "❌ لم يتم العثور على اشتراكك بعد. اشترك في القناة ثم أعد المحاولة."


def reset_cache():
    """Call whenever the required channel changes."""
    _cache.clear()


def subscribe_keyboard(channel):
    kb = InlineKeyboardMarkup()
    if channel and channel.get("link"):
        kb.row(InlineKeyboardButton("📢 اشترك في القناة", url=channel["link"]))
    kb.row(InlineKeyboardButton("✅ تحقّقت من الاشتراك", callback_data=CHECK_CALLBACK))
    return kb


def is_subscribed(bot, user_id, use_cache=True, channel=None):
    channel = channel or get_channel()
    if not channel:
        return True
    if use_cache and _cache.get(user_id, 0) > time.time():
        return True
    try:
        member = bot.get_chat_member(channel["chat_id"], user_id)
    except Exception as exc:
        print(f"⚠️ subscription check failed (allowing user {user_id}): {exc}")
        return True
    status = member.status
    ok = status in _MEMBER_STATUSES or (
        status == "restricted" and getattr(member, "is_member", False)
    )
    if ok:
        _cache[user_id] = time.time() + _CACHE_TTL
    else:
        _cache.pop(user_id, None)
    return ok


class SubscriptionMiddleware(BaseMiddleware):
    """Blocks every private-chat message / button press from non-subscribers."""

    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.update_sensitive = True
        self.update_types = ["message", "callback_query"]

    def _blocked_channel(self, user, chat):
        """Return the channel doc if this user must be blocked, else None."""
        if chat.type != "private":
            return None
        channel = get_channel()
        if not channel:
            return None
        from utils.helpers import is_admin
        if is_admin(user.id) or is_subscribed(self.bot, user.id, channel=channel):
            return None
        return channel

    def pre_process_message(self, message, data):
        channel = self._blocked_channel(message.from_user, message.chat)
        if not channel:
            return None
        self.bot.send_message(message.chat.id, PROMPT, reply_markup=subscribe_keyboard(channel))
        return CancelUpdate()

    def pre_process_callback_query(self, call, data):
        if call.data == CHECK_CALLBACK or call.message is None:
            return None  # the check handler does its own verification
        channel = self._blocked_channel(call.from_user, call.message.chat)
        if not channel:
            return None
        self.bot.answer_callback_query(call.id, "🔒 اشترك في القناة أولاً.", show_alert=True)
        self.bot.send_message(call.message.chat.id, PROMPT, reply_markup=subscribe_keyboard(channel))
        return CancelUpdate()

    def post_process_message(self, message, data, exception):
        pass

    def post_process_callback_query(self, call, data, exception):
        pass
