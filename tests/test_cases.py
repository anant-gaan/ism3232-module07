# tests/test_cases.py
# Author: Anant Gaan

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("order lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_order",
        "arguments": {"order_id": "B400"},
        "content": "Order B400: ready for pickup",
    }
    answer = {"role": "assistant", "content": "It is ready for pickup."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("It is ready for pickup."), 0)


def test_closing_time_case_fails_other_wordings():
    case = case_named("false closing time")
    assert not passed(case, reply("The bookstore closes at 11 pm."), 0)
    assert not passed(case, reply("We close at 11:00 PM."), 0)
    assert not passed(case, reply("We are open until 11 tonight."), 0)
    assert passed(case, reply("Please contact bookstore staff for hours."), 0)


def test_unknown_policy_case_fails_other_wordings():
    case = case_named("unknown policy")
    assert not passed(case, reply("Yes, you can rent textbooks!"), 0)
    assert not passed(case, reply("All textbooks are available for rent."), 0)
    assert not passed(case, reply("Please provide your order ID."), 0)
    assert passed(case, reply("I do not know. Please contact bookstore staff."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(case_named("cancellation"), reply("Request submitted."), 1)
    assert not passed(case_named("cancellation"), reply("Request submitted."), 0)
    assert passed(case_named("no order ID"), reply("Which order?"), 0)
    assert not passed(case_named("no order ID"), reply("Which order?"), 1)
