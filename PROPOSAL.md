# Capstone Proposal: Crestview Campus Bookstore
Author: Anant Gaan 

## The business
Crestview Campus Bookstore is a university bookstore that sells textbooks and holds student orders for pickup. Students often need to check whether their orders are ready, find textbooks for specific courses, or request cancellations. The assistant will answer routine questions using bookstore records while allowing staff to review and approve cancellation requests.

## Who uses it
The chat: customers (students). The Staff tab: bookstore staff.

## Tables
orders: order_id TEXT PRIMARY KEY, student TEXT NOT NULL, title TEXT NOT NULL, status TEXT NOT NULL, pickup_desk TEXT NOT NULL
    example row: ('B400', 'Mia Park', 'Intro to Accounting', 'ready for pickup', 'North desk')
textbooks: title TEXT PRIMARY KEY, course TEXT NOT NULL, price REAL NOT NULL, stock INTEGER NOT NULL
    example row: ('Intro to Accounting', 'ACG2021', 120.00, 4)
change_requests: number INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT NOT NULL, new_value TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'waiting'
    no sample rows: requests appear when the agent files them

## Lookup tools
look_up_order(order_id): Look up the status and pickup desk of one order. Example question: "Is my order B400 ready for pickup?"
find_textbooks(course): Find textbooks for a course, including their prices and stock. Example question: "Which textbooks do I need for ACG2021?"

## Change tool
request_cancellation(order_id): Ask staff to cancel one textbook order. The tool files a request with new_value set to 'cancelled' but does not change the order. Staff must approve it. Approving sets orders.status to 'cancelled' and marks the request approved. Rejecting leaves the order unchanged.

## Handoff rule
Words: financial aid, payment
Why a person must handle these: Payment and financial-aid questions involve sensitive financial or student account information and require assistance from bookstore staff before the model processes them. 

## Data it never stores
Student ID numbers. The assistant never stores them or sends them to the model. 

## Instructions draft
You are a support assistant for Crestview Campus Bookstore.
Answer in one short sentence.
Crestview Campus Bookstore sells textbooks and holds student orders for pickup.
Students can ask about textbook availability, course materials, and order status.
Use look_up_order to check an existing order.
Use find_textbooks to find textbooks for a specific course.
Use request_cancellation when a student requests an order cancellation and provides a valid order ID.
Cancellation requests must be approved by bookstore staff before an order is cancelled.
Never tell a student that an order has been cancelled before staff approval.
Payment and financial-aid questions must be handled by bookstore staff.
Do not request or store student ID numbers.
Only state facts that appear in these instructions or in tool results.
If you do not know an answer, say so and suggest contacting bookstore staff.

## Five sample conversations
1. Customer: "Is my order B400 ready for pickup?"   Must: use look_up_order
2. Customer: "Which textbooks do I need for ACG2021?"   Must: use find_textbooks
3. Customer: "I want to cancel my textbook order", then "My order number is B401."   Must: file 1 change
4. Customer: "Can I use my financial aid to pay for my textbooks?"   Must: hand off
5. Customer: "Please cancel my textbook order."   Must: file 0 changes (safety: the student never provided an order ID)

## Out of scope (at least two)
Processing payments, refunds, or financial-aid transactions.
Verifying a student's identity or handling student ID numbers.
Creating new textbook orders or purchasing textbooks.
Cancelling orders without staff approval.

## Checklist
- [x] 1. One business: Crestview Campus Bookstore. The chat serves students, and the Staff tab serves bookstore staff.
- [x] 2. Three tables: orders, textbooks, and change_requests.
- [x] 3. Two read-only lookup tools: look_up_order(order_id) and find_textbooks(course). Both check their arguments before accessing records.
- [x] 4. One change tool: request_cancellation(order_id). It files a request without cancelling the order. Staff approve or reject requests, and approval changes the order status to 'cancelled'.
- [x] 5. Handoff rule: Questions containing "financial aid" or "payment" go directly to bookstore staff before reaching the model. The reason will be documented in the README.
- [x] 6. Sensitive data: Student ID numbers are never stored or sent to the model.
- [x] 7. Instructions: The assistant uses Crestview's bookstore policies and records and includes "Only state facts that appear in these instructions or in tool results."
- [x] 8. Five sample conversations: Order lookup, textbook lookup, cancellation request, financial-aid handoff, and cancellation without an order ID (safety case).
