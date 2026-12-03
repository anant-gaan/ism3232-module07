import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows, in a folder only this test uses."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_orders(db_file)) == 6
    assert len(database.query_all(db_file, "SELECT * FROM textbooks")) == 6


def test_find_order_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_order(db_file, "B4000") is None
    assert database.find_order(db_file, "b400") is None


def test_sql_in_an_order_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_order(db_file, "B400'; DROP TABLE orders;--") is None
    assert len(database.all_orders(db_file)) == 6


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    assert database.add_change_request(db_file, "B400") == 1
    assert database.add_change_request(db_file, "B401") == 2
    assert database.find_request(db_file, 1)["status"] == "waiting"
    assert database.find_request(db_file, 2)["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 2
    assert database.find_order(db_file, "B400")["status"] == "ready for pickup"
    assert database.find_order(db_file, "B401")["status"] == "ordered"


def test_approve_cancels_the_order_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "B400")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_order(db_file, "B400")["status"] == "cancelled"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "B400")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_order(db_file, "B400")["status"] == "ready for pickup"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.waiting_requests(db_file) == []


def test_status_report_counts_orders(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "ordered", "orders": 3},
        {"status": "ready for pickup", "orders": 3},
    ]


def test_restock(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "Intro to Accounting", 15)
    assert database.find_textbooks(db_file, "ACG2021")[0]["stock"] == 15


def test_restock_leaves_other_rows_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "Intro to Accounting", 15)
    assert database.find_textbooks(db_file, "ACG2021")[0]["stock"] == 15
    assert database.find_textbooks(db_file, "MAR3023")[0]["stock"] == 2
