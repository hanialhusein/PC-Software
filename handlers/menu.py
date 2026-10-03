from utils.state_manager import get_state


def register(bot):

    @bot.message_handler(
        func=lambda m: m.text and not m.text.startswith("/") and not get_state(m.from_user.id)
    )
    def catch_text(msg):
        bot.send_message(msg.chat.id,
                         "استخدم الأزرار للتنقل 👆\nأو /search للبحث عن برنامج.")
