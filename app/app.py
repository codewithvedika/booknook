"""BookNook - a small online bookstore used as an AWS Cloud Consultant capstone.

Runs locally with SQLite + local file storage (no AWS needed), and on AWS with:
  - Amazon RDS (MySQL)  via DATABASE_URL
  - Amazon S3           via S3_BUCKET   (book cover images, private bucket)
  - Amazon SNS          via SNS_TOPIC_ARN (order notification emails)
Credentials are NEVER stored in code: on EC2 the IAM role provides them.
"""
import logging
import os
import uuid

from flask import (Flask, flash, jsonify, redirect, render_template, request,
                   url_for)
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from werkzeug.utils import secure_filename

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("booknook")

ALLOWED_EXT = {"png", "jpg", "jpeg", "gif", "webp"}


def create_app(config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///booknook.db")
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
    app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024  # 4 MB uploads
    app.config["S3_BUCKET"] = os.environ.get("S3_BUCKET", "")
    app.config["SNS_TOPIC_ARN"] = os.environ.get("SNS_TOPIC_ARN", "")
    app.config["AWS_REGION"] = os.environ.get("AWS_REGION", "ap-south-1")
    if config:
        app.config.update(config)

    db.init_app(app)
    with app.app_context():
        db.create_all()
        seed_if_empty()

    # ---------- helpers ----------
    def aws_client(name):
        import boto3  # imported lazily so local mode needs no AWS
        return boto3.client("s3", region_name=os.environ.get("S3_REGION", os.environ["AWS_REGION"]))

    def cover_url(book):    
        if not book.cover_key:
            return url_for("static", filename="placeholder.svg")
        if app.config["S3_BUCKET"]:
            # Private bucket -> temporary (1 hour) signed link
            return aws_client("s3").generate_presigned_url(
                "get_object",
                Params={"Bucket": app.config["S3_BUCKET"], "Key": book.cover_key},
                ExpiresIn=3600)
        return url_for("static", filename="uploads/" + book.cover_key)

    app.jinja_env.globals["cover_url"] = cover_url

    def save_cover(file):
        ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
        if ext not in ALLOWED_EXT:
            raise ValueError("Cover must be png, jpg, jpeg, gif or webp")
        key = f"covers/{uuid.uuid4().hex}-{secure_filename(file.filename)}"
        if app.config["S3_BUCKET"]:
            aws_client("s3").upload_fileobj(
                file, app.config["S3_BUCKET"], key,
                ExtraArgs={"ContentType": file.mimetype})
        else:
            path = os.path.join(app.static_folder, "uploads", key)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            file.save(path)
        return key

    def notify(subject, message):
        arn = app.config["SNS_TOPIC_ARN"]
        if not arn:
            log.info("[local] notification: %s | %s", subject, message)
            return
        try:
            aws_client("sns").publish(TopicArn=arn, Subject=subject, Message=message)
        except Exception:  # never break an order because email failed
            log.exception("SNS publish failed")

    # ---------- routes ----------
    @app.route("/")
    def index():
        books = Book.query.order_by(Book.title).all()
        return render_template("index.html", books=books)

    @app.route("/add", methods=["GET", "POST"])
    def add_book():
        if request.method == "POST":
            try:
                price = float(request.form["price"])
                stock = int(request.form["stock"])
                title = request.form["title"].strip()
                author = request.form["author"].strip()
                if not title or not author or price < 0 or stock < 0:
                    raise ValueError("Please fill all fields with valid values")
                key = None
                f = request.files.get("cover")
                if f and f.filename:
                    key = save_cover(f)
                db.session.add(Book(title=title, author=author, price=price,
                                    stock=stock, cover_key=key))
                db.session.commit()
                flash("Book added!", "ok")
                return redirect(url_for("index"))
            except (ValueError, KeyError) as e:
                flash(str(e), "error")
        return render_template("add.html")

    @app.route("/order/<int:book_id>", methods=["POST"])
    def order(book_id):
        book = db.session.get(Book, book_id)
        if book is None:
            return "Book not found", 404
        name = request.form.get("customer_name", "").strip()
        email = request.form.get("email", "").strip()
        if not name or "@" not in email:
            flash("Enter your name and a valid email", "error")
            return redirect(url_for("index"))
        if book.stock < 1:
            flash("Sorry, out of stock", "error")
            return redirect(url_for("index"))
        book.stock -= 1
        db.session.add(Order(book_id=book.id, customer_name=name, email=email))
        db.session.commit()
        notify("New BookNook order",
               f"{name} ({email}) ordered '{book.title}'. Stock left: {book.stock}")
        flash(f"Thanks {name}! Order placed for '{book.title}'.", "ok")
        return redirect(url_for("index"))

    @app.route("/orders")
    def orders():
        rows = (db.session.query(Order, Book).join(Book, Book.id == Order.book_id)
                .order_by(Order.id.desc()).all())
        return render_template("orders.html", rows=rows)

    # ---------- REST API (cloud API concept) ----------
    @app.route("/api/books")
    def api_books():
        return jsonify([b.to_dict() for b in Book.query.order_by(Book.id).all()])

    @app.route("/api/books/<int:book_id>")
    def api_book(book_id):
        b = db.session.get(Book, book_id)
        return (jsonify(b.to_dict()), 200) if b else (jsonify(error="not found"), 404)

    # ---------- health check (used by the Load Balancer) ----------
    @app.route("/health")
    def health():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify(status="ok", books=db.session.query(func.count(Book.id)).scalar())
        except Exception as e:
            log.exception("health check failed")
            return jsonify(status="error", detail=str(e)), 500

    return app


db = SQLAlchemy()


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    cover_key = db.Column(db.String(300))

    def to_dict(self):
        return dict(id=self.id, title=self.title, author=self.author,
                    price=self.price, stock=self.stock)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey("book.id"), nullable=False)
    customer_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, server_default=func.now())


def seed_if_empty():
    if Book.query.count() == 0:
        db.session.add_all([
            Book(title="The Alchemist", author="Paulo Coelho", price=299.0, stock=10),
            Book(title="Wings of Fire", author="A.P.J. Abdul Kalam", price=250.0, stock=8),
            Book(title="Atomic Habits", author="James Clear", price=399.0, stock=15),
        ])
        db.session.commit()


app = create_app() if os.environ.get("NO_AUTOAPP") != "1" else None

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
