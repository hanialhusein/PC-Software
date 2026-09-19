from db.database import is_admin as _is_admin_db

def is_admin(user_id):
    return _is_admin_db(user_id)

def format_software_info(sw):
    lines = [f"📦 *{sw['name']}*"]
    if sw.get("version"):
        lines.append(f"🏷️ الإصدار: `{sw['version']}`")
    if sw.get("description"):
        lines.append(f"\n{sw['description']}")

    has_64 = sw.get("link_64") or sw.get("file_id_64")
    has_32 = sw.get("link_32") or sw.get("file_id_32")

    if not has_64 and not has_32:
        lines.append("\n⚠️ لا يتوفر رابط حالياً.")

    return "\n".join(lines)
