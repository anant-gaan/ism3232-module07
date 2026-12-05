# tools.py
# Author: Anant Gaan

import database


class CrestviewTools:
    """The tools the model may ask for. Every request is checked in run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_order,
            self.find_textbooks,
            self.request_cancellation,
            self.check_request,
        ]

    def look_up_order(self, order_id):
        """Look up the status and pickup desk of one order.

        Args:
            order_id: The order ID, like B400.
        """
        for word in order_id.upper().split():
            order = database.find_order(self.db_file, word.strip("?.!,"))
            if order is not None:
                if order["status"] == "ready for pickup":
                    return f"Order {order['order_id']} is {order['status']}. Pickup desk: {order['pickup_desk']}."
                return f"Order {order['order_id']} is {order['status']}."
        return "No order with that ID was found. Order IDs look like B400."

    def find_textbooks(self, course):
        """Find textbooks for a course, including prices and stock.

        Args:
            course: The course code, like ACG2021.
        """
        for word in course.upper().split():
            textbooks = database.find_textbooks(self.db_file, word.strip("?.!,"))
            if textbooks:
                results = []
                for textbook in textbooks:
                    results.append(
                        f"{textbook['title']}: ${textbook['price']:.2f}, {textbook['stock']} in stock."
                    )
                return " ".join(results)
        return "No textbooks were found for that course."

    def request_cancellation(self, order_id):
        """Ask staff to cancel one order. Staff must approve it.

        Args:
            order_id: The order ID, like B400.
        """
        order_id = order_id.upper()
        order = database.find_order(self.db_file, order_id)

        if order is None:
            return "No order with that ID was found. Order IDs look like B400."

        if order["status"] == "cancelled":
            return f"Order {order_id} is already cancelled."

        for request in database.waiting_requests(self.db_file):
            if request["order_id"] == order_id:
                return f"Request {request['number']} for order {order_id} is already waiting for staff."

        number = database.add_change_request(self.db_file, order_id)
        return (
            f"Request {number} was sent to staff. The order has not been cancelled yet."
        )

    def check_request(self, number):
        """Check what staff decided about one cancellation request.

        Args:
            number: The request number, like 3.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        order_id = request["order_id"]
        if request["status"] == "waiting":
            return f"Request {number} for order {order_id} is waiting for staff."
        return f"Request {number} for order {order_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every check passes."""
        if name == "look_up_order":
            order_id = self.clean(arguments, "order_id")
            if order_id == "":
                return "The order ID is missing. Ask the customer for it."
            if not self.customer_said(history, order_id):
                return "The customer has not given that order ID. Ask them for it."
            return self.look_up_order(order_id)

        if name == "find_textbooks":
            course = self.clean(arguments, "course")
            if course == "":
                return "The course code is missing. Ask the customer for it."
            if not self.customer_said(history, course):
                return "The customer has not given that course code. Ask them for it."
            return self.find_textbooks(course)

        if name == "request_cancellation":
            order_id = self.clean(arguments, "order_id")
            if order_id == "":
                return "The order ID is missing. Ask the customer for it."
            if not self.customer_said(history, order_id):
                return "The customer has not given that order ID. Ask them for it."
            return self.request_cancellation(order_id)

        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return (
                    "The customer has not given that request number. Ask them for it."
                )
            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
