from utils.subscription import CHECK_CALLBACK, NOT_YET, is_subscribed
from handlers.start import send_welcome


def register(bot):

    @bot.callback_query_handler(func=lambda c: c.data == CHECK_CALLBACK)
    def check_subscription(call):
        if not is_subscribed(bot, call.from_user.id, use_cache=False):
            bot.answer_callback_query(call.id, NOT_YET, show_alert=True)
            return
        bot.answer_callback_query(call.id, "✅ تم التحقق، أهلاً بك!")
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        send_welcome(bot, call.message.chat.id, call.from_user)
