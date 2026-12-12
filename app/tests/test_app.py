import io
import os
import sys

os.environ["NO_AUTOAPP"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest  # noqa: E402

from app import Book, Order, create_app, db  # noqa: E402


@pytest.fixture()
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
        "S3_BUCKET": "",
        "SNS_TOPIC_ARN": "",
    })
    app.static_folder = str(tmp_path)
    with app.test_client() as c:
        yield c, app


def test_home_lists_seed_books(client):
    c, _ = client
    r = c.get("/")
    assert r.status_code == 200 and b"Atomic Habits" in r.data


def test_health(client):
    c, _ = client
    assert c.get("/health").get_json()["status"] == "ok"


def test_api(client):
    c, _ = client
    data = c.get("/api/books").get_json()
    assert len(data) == 3 and {"title", "price", "stock"} <= data[0].keys()
    assert c.get("/api/books/999").status_code == 404


def test_order_reduces_stock(client):
    c, app = client
    with app.app_context():
        before = db.session.get(Book, 1).stock
    r = c.post("/order/1", data={"customer_name": "Asha", "email": "a@b.com"})
    assert r.status_code == 302
    with app.app_context():
        assert db.session.get(Book, 1).stock == before - 1
        assert Order.query.count() == 1


def test_order_validation(client):
    c, app = client
    c.post("/order/1", data={"customer_name": "", "email": "nope"})
    with app.app_context():
        assert Order.query.count() == 0


def test_add_book_with_cover(client):
    c, app = client
    r = c.post("/add", data={
        "title": "New", "author": "Me", "price": "10", "stock": "2",
        "cover": (io.BytesIO(b"\x89PNG fake"), "c.png")},
        content_type="multipart/form-data")
    assert r.status_code == 302
    with app.app_context():
        assert Book.query.filter_by(title="New").one().cover_key.startswith("covers/")


def test_reject_bad_file_type(client):
    c, app = client
    c.post("/add", data={
        "title": "Bad", "author": "Me", "price": "10", "stock": "2",
        "cover": (io.BytesIO(b"x"), "evil.exe")},
        content_type="multipart/form-data")
    with app.app_context():
        assert Book.query.filter_by(title="Bad").count() == 0
