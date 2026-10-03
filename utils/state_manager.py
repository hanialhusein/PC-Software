# Per-user session stored in memory.
# Each user gets:
#   arch        : "64" | "32" | None
#   nav_stack   : list of category _id strings (breadcrumb), [] = root
#   state       : current FSM state string for admin flows
#   state_data  : dict accumulating data during multi-step admin flows

_sessions = {}

def _get(user_id):
    if user_id not in _sessions:
        _sessions[user_id] = {
            "arch": None,
            "nav_stack": [],
            "program_context": None,
            "search_context": None,
            "state": None,
            "state_data": {},
        }
    return _sessions[user_id]

# ── Arch ──────────────────────────────────────────────────────────────────────

def set_arch(user_id, arch):
    _get(user_id)["arch"] = arch

def get_arch(user_id):
    return _get(user_id).get("arch")

# ── Navigation stack ──────────────────────────────────────────────────────────

def push_nav(user_id, cat_id):
    _get(user_id)["nav_stack"].append(str(cat_id))

def pop_nav(user_id):
    stack = _get(user_id)["nav_stack"]
    if stack:
        stack.pop()

def current_cat(user_id):
    stack = _get(user_id)["nav_stack"]
    return stack[-1] if stack else None

# Used when showing a program detail screen so Back returns to the category list,
# not to the previous category/root screen.
def set_program_context(user_id, cat_id):
    _get(user_id)["program_context"] = str(cat_id) if cat_id is not None else None

def get_program_context(user_id):
    return _get(user_id).get("program_context")

def clear_program_context(user_id):
    _get(user_id)["program_context"] = None

def reset_nav(user_id):
    s = _get(user_id)
    s["nav_stack"] = []
    s["program_context"] = None
    s["search_context"] = None

def set_search_context(user_id, query):
    _get(user_id)["search_context"] = query

def get_search_context(user_id):
    return _get(user_id).get("search_context")

def clear_search_context(user_id):
    _get(user_id)["search_context"] = None

# ── FSM state ─────────────────────────────────────────────────────────────────

def set_state(user_id, state, data=None):
    s = _get(user_id)
    s["state"] = state
    s["state_data"] = data or {}

def get_state(user_id):
    return _get(user_id)["state"]

def get_state_data(user_id):
    return _get(user_id)["state_data"]

def update_state_data(user_id, **kwargs):
    _get(user_id)["state_data"].update(kwargs)

def clear_state(user_id):
    s = _get(user_id)
    s["state"] = None
    s["state_data"] = {}
