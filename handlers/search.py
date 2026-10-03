from utils.state_manager import set_search_context, clear_search_context
from utils.keyboards import search_results_keyboard
from db.database import search_software


def register(bot):

    @bot.message_handler(commands=["search"])
    def search_cmd(msg):
        parts = msg.text.split(maxsplit=1)
        if len(parts) < 2 or not parts[1].strip():
            bot.send_message(msg.chat.id, "الاستخدام: /search اسم_البرنامج\nمثال: /search vlc")
            return

        query = parts[1].strip()
        results = search_software(query)

        if not results:
            clear_search_context(msg.from_user.id)
            bot.send_message(msg.chat.id, f"❌ لم أجد أي برنامج يطابق: *{query}*", parse_mode="Markdown")
            return

        set_search_context(msg.from_user.id, query)
        bot.send_message(
            msg.chat.id,
            f"🔍 نتائج البحث عن: {query}",
            reply_markup=search_results_keyboard(results),
        )
