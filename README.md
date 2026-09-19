# PC Software Bot 🤖

## Setup

### 1. Configure .env
```bash
cp .env.example .env
```
Edit `.env`:
```
BOT_TOKEN=your_bot_token_here
MONGO_URI=mongodb://mongo:27017
DB_NAME=pc_software_bot
```

### 2. Run with Docker
```bash
docker-compose up -d --build
```

### 3. Seed DB (first time only)
Get your Telegram user ID from [@userinfobot](https://t.me/userinfobot), then:
```bash
docker-compose exec bot python seed.py 123456789
```
This seeds all categories/programs and sets you as the first admin.

---

## Admin Commands

| Command | Action |
|---|---|
| `/admin` | Show all commands |
| `/add` | Add a program (conversational flow) |
| `/addcat` | Add a category |
| `/edit` | Edit a program |
| `/delprog` | Delete a program |
| `/delcat` | Delete a category + its programs |
| `/listcats` | List all categories |
| `/listprogs` | List all programs |
| `/addadmin` | Add a new admin (by user_id) |
| `/removeadmin` | Remove an admin |
| `/listadmins` | List all admins |
| `/broadcast` | Send message to all users |
| `/stats` | Users / programs / admins count |

## User Commands

- `/start` — pick arch (64bit/32bit), browse categories
- `/search <name>` — search for any program

## Adding a Program
```
/add
Bot: اسم البرنامج؟        → VLC Media Player
Bot: اختر الفئة           → [tap Media Players]
Bot: رابط 64bit؟          → paste link or send file directly
Bot: رابط 32bit؟          → /skip
Bot: الإصدار؟             → 3.0.21
Bot: وصف؟                 → /skip
Bot: ✅ تمت الإضافة
```

## Adding an Admin
```
/addadmin
Bot: أرسل user_id
You: 987654321
Bot: ✅ تم إضافة 987654321 كأدمن
```

## Architecture

```
bot.py               ← entry, auto-imports handlers + callbacks
seed.py              ← one-time seeder (python seed.py <user_id>)
db/database.py       ← all MongoDB ops (categories, software, users, admins)
handlers/
  start.py           ← /start, arch picker
  menu.py            ← category/program navigation
  search.py          ← /search
  admin.py           ← all admin commands + FSM
callbacks/
  navigation.py      ← file sending
  admin_cb.py        ← confirm/edit inline callbacks
utils/
  state_manager.py   ← per-user session (arch, nav stack, FSM state)
  keyboards.py       ← keyboard builders
  helpers.py         ← is_admin() → queries admins collection
```

## MongoDB Collections

| Collection | Purpose |
|---|---|
| `categories` | Category tree (parent_id = None for root) |
| `software` | Programs with 32/64 links or file_ids |
| `users` | All users who started the bot |
| `admins` | Admin user_ids managed from within the bot |
