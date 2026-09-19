from utils.state_manager import get_arch
from utils.helpers import format_software_info
from utils.keyboards import download_keyboard
from db.database import search_software


def register(bot):

    @bot.message_handler(commands=["search"])
    def search_cmd(msg):
        parts = msg.text.split(maxsplit=1)
        if len(parts) < 2 or not parts[1].strip():
            bot.send_message(msg.chat.id, "الاستخدام: /search اسم_البرنامج\nمثال: /search vlc")
            return

        query = parts[1].strip()
        arch  = get_arch(msg.from_user.id) or "64"
        results = search_software(query)

        if not results:
            bot.send_message(msg.chat.id, f"❌ لم أجد أي برنامج يطابق: *{query}*", parse_mode="Markdown")
            return

        bot.send_message(msg.chat.id, f"🔍 نتائج البحث عن *{query}*:", parse_mode="Markdown")
        for sw in results:
            info = format_software_info(sw, arch)
            kb   = download_keyboard(str(sw["_id"]), sw)
            bot.send_message(msg.chat.id, info, parse_mode="Markdown", reply_markup=kb)
