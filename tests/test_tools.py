import database
from tools import CrestviewTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return CrestviewTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_order_id_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    text = "Is my order B400 ready for pickup?"
    reply = tools.run("look_up_order", {"order_id": text}, customer(text))
    assert "B400" in reply
    assert "ready for pickup" in reply
    assert "North desk" in reply


def test_cancellation_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_cancellation",
        {"order_id": "B400"},
        customer("Please cancel order B400."),
    )
    assert "Request 1 was sent to staff" in reply
    assert "The order has not been cancelled yet" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert database.find_order(tools.db_file, "B400")["status"] == "ready for pickup"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_order", {"order_id": "B400"}, customer("Delete B400."))
    assert reply == "There is no tool named delete_order."


def test_missing_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("request_cancellation", {}, customer("Cancel my order."))
    assert "The order ID is missing" in reply
    assert database.waiting_requests(tools.db_file) == []


def test_made_up_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_order", {"order_id": "B401"}, customer("Where is B400?"))
    assert "has not given that order ID" in reply


def test_duplicate_cancellation_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    tools.request_cancellation("B400")
    reply = tools.request_cancellation("B400")
    assert "already waiting" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1


def test_cancelled_order_cannot_be_cancelled_again(tmp_path):
    tools = make_tools(tmp_path)
    tools.request_cancellation("B400")
    database.approve_request(tools.db_file, 1)
    reply = tools.request_cancellation("B400")
    assert "already cancelled" in reply
    assert database.waiting_requests(tools.db_file) == []
    assert database.find_order(tools.db_file, "B400")["status"] == "cancelled"
