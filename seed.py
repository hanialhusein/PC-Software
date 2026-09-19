"""
Seed the database with categories, programs, and the first admin.

Usage:
    python seed.py <admin_user_id>

Example:
    python seed.py 123456789
"""

import sys
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from datetime import datetime

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"))
db     = client[os.getenv("DB_NAME", "pc_software_bot")]

categories_col = db["categories"]
software_col   = db["software"]
admins_col     = db["admins"]


def seed(first_admin_id: int):
    categories_col.drop()
    software_col.drop()
    admins_col.drop()
    print("🗑️  Dropped existing collections.")

    # First admin
    admins_col.insert_one({
        "user_id": first_admin_id,
        "username": None,
        "added_by": None,
        "added_at": datetime.utcnow(),
    })
    print(f"👤 First admin: {first_admin_id}")

    # ── Helper to insert a root category ─────────────────────────────────────
    def root(name, order):
        rid = categories_col.insert_one(
            {"name": name, "parent_id": None, "order": order}
        ).inserted_id
        print(f"  📁 {name}")
        return rid

    # ── Helper to insert a subcategory ────────────────────────────────────────
    def sub(name, parent_id, order):
        sid = categories_col.insert_one(
            {"name": name, "parent_id": parent_id, "order": order}
        ).inserted_id
        print(f"      └─ {name}")
        return sid

    # ── Helper to build a program doc ─────────────────────────────────────────
    def prog(name, cat_id, version=None, description=None):
        return {
            "name": name,
            "category_id": cat_id,
            "link_64": None, "link_32": None,
            "file_id_64": None, "file_id_32": None,
            "version": version,
            "description": description,
            "added_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        }

    programs = []

    # ─────────────────────────────────────────────────────────────────────────
    # 1. 🔧 Runtimes
    # ─────────────────────────────────────────────────────────────────────────
    runtimes_id = root("🔧 Runtimes", 1)
    for name in [
        "Visual C++ Runtimes", "Java Runtime", "OpenAL",
        "DirectX 11", ".Net Framework", "Microsoft XNA Framework",
    ]:
        programs.append(prog(name, runtimes_id))

    # ─────────────────────────────────────────────────────────────────────────
    # 2. 🛡️ Security & Privacy
    # ─────────────────────────────────────────────────────────────────────────
    security_id = root("🛡️ Security & Privacy", 2)

    av_id = sub("Antiviruses", security_id, 1)
    for name in ["McAfee", "Kaspersky", "ESET", "Avira", "360 TotalSecurity"]:
        programs.append(prog(name, av_id))

    vpn_id = sub("VPN", security_id, 2)
    for name in ["Windscribe", "Proton VPN", "Psiphon", "Freedom VPN"]:
        programs.append(prog(name, vpn_id))

    for name, desc in [
        ("USB Security Suite",              "حماية USB من الفيروسات."),
        ("Microsoft Activation Scripts (MAS)", "تفعيل ويندوز وأوفيس بدون مفتاح."),
        ("Stop Windows Updates",            "إيقاف تحديثات ويندوز بشكل نهائي."),
    ]:
        programs.append(prog(name, security_id, description=desc))

    # ─────────────────────────────────────────────────────────────────────────
    # 3. 🌐 Internet & Communication
    # ─────────────────────────────────────────────────────────────────────────
    internet_id = root("🌐 Internet & Communication", 3)

    browsers_id = sub("Browsers", internet_id, 1)
    for name in ["Microsoft Edge", "Google Chrome", "Mozilla Firefox",
                 "Brave", "Opera", "Bing"]:
        programs.append(prog(name, browsers_id))

    dl_id = sub("Download Managers", internet_id, 2)
    for name, desc in [
        ("IDM",                  "Internet Download Manager — أسرع مدير تحميل."),
        ("JDownloader",          "تحميل مجاني ومفتوح المصدر."),
        ("Free Download Manager","مدير تحميل مجاني وخفيف."),
    ]:
        programs.append(prog(name, dl_id, description=desc))

    social_id = sub("Social Media", internet_id, 3)
    for name in ["Discord", "Facebook", "Messenger", "Telegram", "WhatsApp"]:
        programs.append(prog(name, social_id))

    # ─────────────────────────────────────────────────────────────────────────
    # 4. 🎨 Creative & Design
    # ─────────────────────────────────────────────────────────────────────────
    creative_id = root("🎨 Creative & Design", 4)

    adobe_id = sub("Adobe", creative_id, 1)
    for name in ["Acrobat Reader", "Photoshop", "Lightroom", "Illustrator", "Premiere"]:
        programs.append(prog(name, adobe_id))

    design_id = sub("Design & Edit", creative_id, 2)
    for name in [
        "AutoCAD Electrical", "Keyshot", "Filmora", "Blender",
        "Rhino", "CorelDRAW", "Autodesk Eagle", "Altium Designer", "Adobe Figma",
    ]:
        programs.append(prog(name, design_id))

    # ─────────────────────────────────────────────────────────────────────────
    # 5. 💻 Development & Engineering
    # ─────────────────────────────────────────────────────────────────────────
    dev_id = root("💻 Development & Engineering", 5)
    for name, desc in [
        ("Visual Studio Code",  "محرر كود من Microsoft."),
        ("Mikro C Pro for PIC", "بيئة تطوير PIC."),
        ("Mathcad",             "برنامج الحسابات الهندسية."),
        ("Zuken E3.series",     "برنامج التصميم الكهربائي."),
        ("Revit Structure",     "هندسة إنشائية من Autodesk."),
    ]:
        programs.append(prog(name, dev_id, description=desc))

    # ─────────────────────────────────────────────────────────────────────────
    # 6. 🔨 System Tools
    # ─────────────────────────────────────────────────────────────────────────
    system_id = root("🔨 System Tools", 6)

    comp_id = sub("Compressors", system_id, 1)
    for name in ["WinRAR", "7-Zip", "Ultra ISO"]:
        programs.append(prog(name, comp_id))

    office_id = sub("Office & Docs", system_id, 2)
    for name, desc in [
        ("Microsoft Office",       "حزمة أوفيس الكاملة."),
        ("WPS Office",             "بديل مجاني لـ Microsoft Office."),
        ("Wondershare PDFelement", "تحرير ملفات PDF احترافياً."),
        ("Notepad++",              "محرر نصوص متقدم."),
        ("PDF Reader",             "قارئ ملفات PDF خفيف."),
    ]:
        programs.append(prog(name, office_id, description=desc))

    disk_id = sub("Disk & Flash", system_id, 3)
    for name, desc in [
        ("BalenaEtcher", "حرق الملفات على USB/SD."),
        ("Rufus",        "إنشاء USB بوتابل."),
    ]:
        programs.append(prog(name, disk_id, description=desc))

    maint_id = sub("Maintenance", system_id, 4)
    for name, desc in [
        ("CCleaner",            "تنظيف وتحسين أداء الجهاز."),
        ("Advanced SystemCare", "صيانة وتسريع الجهاز."),
        ("Data Recovery",       "استعادة الملفات المحذوفة."),
        ("Format Factory",      "تحويل صيغ الملفات."),
    ]:
        programs.append(prog(name, maint_id, description=desc))

    monitor_id = sub("Monitoring", system_id, 5)
    for name, desc in [
        ("Monitorers",       "مراقبة أداء الجهاز."),
        ("I/O Tester",       "اختبار سرعة القرص."),
        ("Search Everything","بحث فوري عن الملفات."),
        ("Care U Eyes Pro",  "حماية العيون من الإجهاد."),
    ]:
        programs.append(prog(name, monitor_id, description=desc))

    # ─────────────────────────────────────────────────────────────────────────
    # 7. 📱 Mobile & Remote
    # ─────────────────────────────────────────────────────────────────────────
    mobile_id = root("📱 Mobile & Remote", 7)

    emu_id = sub("Android Emulators", mobile_id, 1)
    for name in ["Gameloop", "Bluestacks"]:
        programs.append(prog(name, emu_id))

    mtools_id = sub("Mobile Tools", mobile_id, 2)
    for name, desc in [
        ("Odin",               "فلاش روم لأجهزة Samsung."),
        ("Wondershare Dr Fone","استعادة بيانات الهاتف."),
        ("SHAREit",            "مشاركة الملفات بين الأجهزة."),
    ]:
        programs.append(prog(name, mtools_id, description=desc))

    remote_id = sub("Remote & Network", mobile_id, 3)
    for name, desc in [
        ("TeamViewer",  "التحكم عن بُعد بالأجهزة."),
        ("AnyDesk",     "التحكم عن بُعد بالأجهزة."),
        ("VMware Workstation", "تشغيل أنظمة تشغيل افتراضية."),
        ("Selfish Net", "التحكم في سرعة الشبكة."),
        ("Net Limiter", "تحديد سرعة الإنترنت لكل برنامج."),
        ("uTorrent Pro","تحميل ملفات التورنت."),
    ]:
        programs.append(prog(name, remote_id, description=desc))

    # ─────────────────────────────────────────────────────────────────────────
    # 8. 🎬 Media
    # ─────────────────────────────────────────────────────────────────────────
    media_id = root("🎬 Media", 8)
    for name in ["VLC Media Player", "PotPlayer", "AIMP", "Picasa"]:
        programs.append(prog(name, media_id))

    # ─────────────────────────────────────────────────────────────────────────
    # 9. 🖥️ PC Drivers
    # ─────────────────────────────────────────────────────────────────────────
    drivers_id = root("🖥️ PC Drivers", 9)
    for name in [
        "Driverpack Online", "Iobit Driver Booster Pro",
        "Intel Driver Support Assistant", "Driver Talent Pro", "Driver Easy Pro",
    ]:
        programs.append(prog(name, drivers_id))

    # ─────────────────────────────────────────────────────────────────────────
    # 10. 🪟 Windows Versions  (info-only, no programs — handled in DESC_MAP)
    # ─────────────────────────────────────────────────────────────────────────
    root("🪟 Windows Versions", 10)

    # ── Insert all programs ───────────────────────────────────────────────────
    software_col.insert_many(programs)
    print(f"\n✅ Seeded {len(programs)} programs across 9 categories.")
    print("⚠️  All download links are empty — fill via /edit in the bot.")
    print(f"\n🚀 Ready. Start the bot and send /admin to get started.")


if __name__ == "__main__":
    if len(sys.argv) < 2 or not sys.argv[1].strip().lstrip("-").isdigit():
        print("Usage: python seed.py <your_telegram_user_id>")
        print("Example: python seed.py 123456789")
        print("\nGet your ID from @userinfobot on Telegram.")
        sys.exit(1)
    seed(int(sys.argv[1]))
