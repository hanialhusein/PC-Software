import dns.resolver

dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
dns.resolver.default_resolver.nameservers = ["8.8.8.8", "1.1.1.1"]

from http import client
import os
import importlib
import warnings
import telebot
from dotenv import load_dotenv

# Temporary suppression: cryptography emits a deprecation warning
# for non-positive certificate serial numbers. This is noisy on
# startup and may be addressed by rotating/fixing the server cert.
try:
    # cryptography exposes a specific warning class; import lazily so
    # environments without it won't crash.
    from cryptography.utils import CryptographyDeprecationWarning
    warnings.filterwarnings("ignore", category=CryptographyDeprecationWarning)
except Exception:
    pass

load_dotenv()

bot = telebot.TeleBot(os.environ["BOT_TOKEN"], parse_mode=None)

def auto_import(folder):
    for filename in sorted(os.listdir(folder)):
        if filename.endswith(".py") and not filename.startswith("_"):
            module_path = f"{folder}.{filename[:-3]}"
            module = importlib.import_module(module_path)
            if hasattr(module, "register"):
                module.register(bot)
                print(f"  ✅ loaded {module_path}")

if __name__ == "__main__":
    print("🔧 Loading handlers...")
    auto_import("handlers")
    print("🔧 Loading callbacks...")
    auto_import("callbacks")
    bot.delete_webhook(drop_pending_updates=False)
    print("🤖 Bot is running...")
    bot.infinity_polling(timeout=30, long_polling_timeout=30)
