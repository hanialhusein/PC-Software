import os
import re
from datetime import datetime, timezone
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(
    os.getenv("MONGO_URI", "mongodb://localhost:27017"),
    serverSelectionTimeoutMS=5000,
)

try:
    client.admin.command("ping")
    print("✅ MongoDB ping successful")
except Exception as exc:
    print(f"❌ MongoDB ping failed: {exc}")
    raise

db = client[os.getenv("DB_NAME", "pc_software_bot")]

categories_col = db["categories"]
software_col   = db["software"]
users_col      = db["users"]
admins_col     = db["admins"]
channels_col   = db["channels"]

# Make sure the collection physically exists (Mongo otherwise creates it on first insert).
try:
    if "channels" not in db.list_collection_names():
        db.create_collection("channels")
except Exception as exc:
    print(f"⚠️ Could not create channels collection: {exc}")

# ── Type safety for reference fields ─────────────────────────────────────────
# Fields that must always be stored as ObjectId, per collection. Telegram
# callback data and user text always arrive as str, so every write converts.
_OBJECT_ID_FIELDS = {
    "software":   ("category_id",),
    "categories": ("parent_id",),
}

def _normalize(collection, fields):
    """Return fields with reference fields converted to ObjectId (str or ObjectId in)."""
    for key in _OBJECT_ID_FIELDS.get(collection, ()):
        if fields.get(key) is not None:
            fields[key] = ObjectId(fields[key])
    return fields

def _install_validators():
    """DB-level guard: Mongo rejects str values in reference fields.

    'moderate' leaves already-stored legacy documents alone but validates all
    inserts and any update to documents that are currently valid.
    """
    for name, keys in _OBJECT_ID_FIELDS.items():
        props = {k: {"bsonType": ["objectId", "null"]} for k in keys}
        try:
            db.command(
                "collMod", name,
                validator={"$jsonSchema": {"bsonType": "object", "properties": props}},
                validationLevel="moderate",
                validationAction="error",
            )
        except Exception as exc:
            print(f"⚠️ Could not install validator on {name}: {exc}")

_install_validators()

# Remove legacy URL fields now that files are stored by Telegram file ID.
software_col.update_many({}, {"$unset": {"link_64": "", "link_32": ""}})

# ── Admin helpers ─────────────────────────────────────────────────────────────

def _normalize_user_id(user_id):
    if user_id is None:
        return None
    if isinstance(user_id, str):
        user_id = user_id.strip()
    try:
        return int(user_id)
    except (TypeError, ValueError):
        return user_id


def is_admin(user_id):
    normalized = _normalize_user_id(user_id)
    query = {"$or": [
        {"user_id": normalized},
        {"user_id": str(normalized)},
    ]}
    return admins_col.find_one(query) is not None


def add_admin(user_id, username=None, added_by=None):
    from datetime import datetime
    normalized = _normalize_user_id(user_id)
    if admins_col.find_one({"$or": [{"user_id": normalized}, {"user_id": str(normalized)}]}):
        return False  # already admin
    admins_col.insert_one({
        "user_id": normalized,
        "username": username,
        "added_by": added_by,
        "added_at": datetime.now(timezone.utc),
    })
    return True


def remove_admin(user_id):
    normalized = _normalize_user_id(user_id)
    result = admins_col.delete_many({"$or": [{"user_id": normalized}, {"user_id": str(normalized)}]})
    return result.deleted_count > 0

def get_all_admins():
    return list(admins_col.find())

def admin_count():
    return admins_col.count_documents({})

# ── Required-channel helpers ──────────────────────────────────────────────────
# At most one document: the channel users must join before using the bot.
#   chat_id, title, username (no @, may be None), link (join URL, may be None),
#   added_by, added_at

_CHANNEL_KEY = "required_channel"

def get_channel():
    return channels_col.find_one({"_id": _CHANNEL_KEY})

def set_channel(chat_id, title=None, username=None, link=None, added_by=None):
    channels_col.replace_one(
        {"_id": _CHANNEL_KEY},
        {
            "_id": _CHANNEL_KEY,
            "chat_id": chat_id,
            "title": title,
            "username": username,
            "link": link,
            "added_by": added_by,
            "added_at": datetime.now(timezone.utc),
        },
        upsert=True,
    )

def remove_channel():
    return channels_col.delete_one({"_id": _CHANNEL_KEY}).deleted_count > 0

# ── Category helpers ──────────────────────────────────────────────────────────

def get_root_categories():
    return list(categories_col.find({"parent_id": None}).sort("order", 1))

def get_subcategories(parent_id):
    return list(categories_col.find({"parent_id": ObjectId(parent_id)}).sort("order", 1))

def get_category(cat_id):
    return categories_col.find_one({"_id": ObjectId(cat_id)})

def get_category_by_name(name):
    return categories_col.find_one({"name": {"$regex": f"^{name}$", "$options": "i"}})

def insert_category(name, parent_id=None, order=99):
    doc = _normalize("categories", {"name": name, "parent_id": parent_id or None, "order": order})
    return categories_col.insert_one(doc).inserted_id

def update_category(cat_id, **fields):
    fields = _normalize("categories", fields)
    categories_col.update_one({"_id": ObjectId(cat_id)}, {"$set": fields})

def delete_category(cat_id):
    categories_col.delete_one({"_id": ObjectId(cat_id)})
    software_col.delete_many({"category_id": ObjectId(cat_id)})

# ── Software helpers ──────────────────────────────────────────────────────────

def get_software_in_category(cat_id):
    return list(software_col.find({"category_id": ObjectId(cat_id)}).sort("name", 1))

def get_software_by_name(name):
    return software_col.find_one({"name": {"$regex": f"^{name}$", "$options": "i"}})

def search_software(query):
    pattern = re.escape(query.strip())
    return list(software_col.find({
        "$or": [
            {"name": {"$regex": pattern, "$options": "i"}},
            {"description": {"$regex": pattern, "$options": "i"}},
        ]
    }).sort("name", 1).limit(10))

def get_software(sw_id):
    return software_col.find_one({"_id": ObjectId(sw_id)})

def insert_software(name, category_id, file_id_64=None, file_id_32=None,
                    version=None, description=None):
    now = datetime.now(timezone.utc)
    doc = {
        "name": name,
        "category_id": category_id,
        "file_id_64": file_id_64,
        "file_id_32": file_id_32,
        "version": version,
        "description": description,
        "added_at": now,
        "updated_at": now,
    }
    return software_col.insert_one(_normalize("software", doc)).inserted_id

def update_software(sw_id, **fields):
    fields = _normalize("software", fields)
    fields["updated_at"] = datetime.now(timezone.utc)
    software_col.update_one({"_id": ObjectId(sw_id)}, {"$set": fields})

def add_software_file(sw_id, arch, file_id):
    field = f"file_id_{arch}"
    software = software_col.find_one({"_id": ObjectId(sw_id)}, {field: 1}) or {}
    current = software.get(field)
    files = current if isinstance(current, list) else ([current] if current else [])
    if file_id not in files:
        files.append(file_id)
    software_col.update_one(
        {"_id": ObjectId(sw_id)},
        {"$set": {field: files, "updated_at": datetime.now(timezone.utc)}},
    )

def remove_software_file(sw_id, arch, file_id):
    field = f"file_id_{arch}"
    software = software_col.find_one({"_id": ObjectId(sw_id)}, {field: 1}) or {}
    current = software.get(field)
    files = current if isinstance(current, list) else ([current] if current else [])
    files = [existing for existing in files if existing != file_id]
    software_col.update_one(
        {"_id": ObjectId(sw_id)},
        {"$set": {field: files, "updated_at": datetime.now(timezone.utc)}},
    )

def delete_software(sw_id):
    software_col.delete_one({"_id": ObjectId(sw_id)})

def get_all_software():
    return list(software_col.find().sort("added_at", -1))

# ── User helpers ──────────────────────────────────────────────────────────────

def get_user(user_id):
    return users_col.find_one({"user_id": user_id})

def upsert_user(user_id, username=None, name=None):
    from datetime import datetime
    now = datetime.now(timezone.utc)
    if users_col.find_one({"user_id": user_id}, {"_id": 1}):
        users_col.update_one(
            {"user_id": user_id},
            {"$set": {"name": name, "username": username, "last_seen": now}},
        )
        return

    users_col.insert_one({
        "name": name,
        "username": username,
        "user_id": user_id,
        "notify_new": True,
        "joined_at": now,
        "last_seen": now,
    })

def get_all_user_ids():
    return [u["user_id"] for u in users_col.find({}, {"user_id": 1})]

def count_users():
    return users_col.count_documents({})