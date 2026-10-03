from utils.state_manager import reset_nav, clear_state
from db.database import upsert_user, get_user, get_all_admins, get_root_categories
from utils.keyboards import categories_keyboard
from utils.helpers import is_admin

WELCOME = (
    "مرحباً بك سيدي 🌹\n\n"
    "أعلم أنك انتهيت للتو من تهيئة جهاز الكمبيوتر الخاص بك. 👨‍💻\n\n"
    "ولكن الأمر لم يتم هنا..\n\n"
    "من المحتمل أنك واجهت بعضاً من الأخطاء المزعجة ⚠️\n"
    "أثناء لعب الألعاب أو ربما فتح أي نوع من البرامج على جهازك\n\n"
    "أنا هنا لمساعدتك في إعداد جهاز الكمبيوتر الخاص بك كما ينبغي ✨\n\n"
    "اختر القسم الذي تريده:"
)


def register(bot):

    @bot.message_handler(commands=["start"])
    def start(msg):
        user_id = msg.from_user.id
        is_new  = get_user(user_id) is None

        upsert_user(
            user_id,
            username=msg.from_user.username,
            name=msg.from_user.first_name,
        )
        clear_state(user_id)
        reset_nav(user_id)

        cats = get_root_categories()
        bot.send_message(msg.chat.id, WELCOME,
                         reply_markup=categories_keyboard(
                             cats,
                             show_back=False,
                             show_home=False,
                             add_category_callback=(
                                 "add_category_menu:root" if is_admin(user_id) else None
                             ),
                             delete_category_callback=(
                                 "delete_category_menu:root" if is_admin(user_id) else None
                             ),
                             add_program_callback=None,
                             edit_category_callback="edit_root_menu" if is_admin(user_id) else None,
                         ))

        if is_new:
            name     = msg.from_user.first_name or ""
            username = f"@{msg.from_user.username}" if msg.from_user.username else "بدون يوزر"
            notif = (
                f"👤 *مستخدم جديد!*\n\n"
                f"الاسم: {name}\n"
                f"اليوزر: `{username}`\n"
                f"ID: `{user_id}`"
            )
            for admin in get_all_admins():
                try:
                    bot.send_message(admin["user_id"], notif, parse_mode="Markdown")
                except Exception:
                    pass
