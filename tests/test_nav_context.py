from utils.state_manager import (
    clear_program_context,
    current_cat,
    get_program_context,
    push_nav,
    reset_nav,
    set_program_context,
)


def test_program_back_keeps_current_category():
    user_id = 123
    reset_nav(user_id)

    push_nav(user_id, "cat_a")
    set_program_context(user_id, "cat_a")

    assert current_cat(user_id) == "cat_a"
    assert get_program_context(user_id) == "cat_a"

    clear_program_context(user_id)
    assert get_program_context(user_id) is None
