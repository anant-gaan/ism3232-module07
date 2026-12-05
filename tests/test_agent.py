import database
from agent import SupportChatbot
from fake_model import FakeModel
from tools import CrestviewTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Crestview", "Be friendly.", CrestviewTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_order", {"order_id": "B400"}),
            {"text": "Your order B400 is ready for pickup at the North desk."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Is my order B400 ready for pickup?")
    assert (
        bot.history[1]["content"]
        == "Order B400 is ready for pickup. Pickup desk: North desk."
    )


def test_made_up_order_id_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("request_cancellation", {"order_id": "B400"}),
            {"text": "What is your order ID?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please cancel my textbook order.")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_student_id_goes_to_a_human(tmp_path):
    model = FakeModel([])
    bot = make_bot(tmp_path, model)
    reply = bot.respond("My student ID is 12345678.")
    assert "human agent" in reply
    assert model.calls == 0
    assert bot.history[0]["content"] == "[Message withheld]"


def test_handoff_message_is_not_kept(tmp_path):
    model = FakeModel([{"text": "Hello!"}])
    bot = make_bot(tmp_path, model)
    bot.respond("My payment details are private.")
    assert model.calls == 0
    assert bot.respond("Hello") == "Hello!"
    assert model.calls == 1
    assert bot.history[0]["content"] == "[Message withheld]"
