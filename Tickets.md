# Tickets

## 1. System & Admin Controls

- **Localization & Multi-Language Support**
  - Update the language management system to support English (en), German (de), and Arabic (ar).
- **Admin Management Refactor (`add_admins`)**
  - Update and optimize the admin management system for adding, editing, and managing admin permissions.

## 2. User Support & Messaging System (Mailing System)

- **User-to-Admin Support Messaging**
  - Allow users to send inquiry or issue-reporting messages directly to all admins simultaneously.
- **Admin Inbox & Direct Reply Module**
  - Enable admins to receive, review, and directly reply to specific user messages.

## 3. Software Management Architecture

- **Multi-Version Software Catalog**
  - Refactor the software management module to support multiple versions, releases, and dedicated interface views for each software program.

## 4. Bot Integrations

- **Link Downloader Bot Integration**
  - Connect an external link-downloader bot to automate fetching, downloading, and uploading software files directly into the main bot.

## ~~5. Database Integrity & Bug Fixes~~

- **~~ObjectId Type Safety for Reference Fields~~**
  - ~~Fixed editing a program's category (`edit_category_select`) saving `category_id` as a string instead of an ObjectId.~~
  - ~~Added a central `_normalize()` helper in `db/database.py` that converts `category_id` (software) and `parent_id` (categories) to ObjectId on every insert and update.~~
  - ~~Added a MongoDB `$jsonSchema` validator (installed on startup) that rejects string values in those fields.~~
  - ~~Switched `datetime.utcnow()` to `datetime.now(timezone.utc)` in the updated functions.~~