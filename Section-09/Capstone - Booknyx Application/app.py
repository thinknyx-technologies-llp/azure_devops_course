import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_

db = SQLAlchemy()

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    author = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    condition = db.Column(db.String(30), nullable=False)
    owner = db.Column(db.String(80), nullable=False)
    cover = db.Column(db.String(80), nullable=False, default="default.svg")
    status = db.Column(db.String(20), nullable=False, default="Available")

class ExchangeRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey("book.id"), nullable=False)
    requester = db.Column(db.String(80), nullable=False)
    message = db.Column(db.String(300), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    book = db.relationship("Book", backref="exchange_requests")

SAMPLE_BOOKS = [
    dict(title="Atomic Habits", author="James Clear", category="Personal Growth", condition="Like new", owner="Maya", cover="atomic-habits.svg"),
    dict(title="The Alchemist", author="Paulo Coelho", category="Fiction", condition="Good", owner="Arjun", cover="the-alchemist.svg"),
    dict(title="Clean Code", author="Robert C. Martin", category="Technology", condition="Very good", owner="Nisha", cover="clean-code.svg"),
    dict(title="The Silent Patient", author="Alex Michaelides", category="Mystery", condition="Good", owner="Kabir", cover="silent-patient.svg"),
]

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "local-booknyx-key"),
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", "sqlite:///bookloop.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        LOAD_SAMPLE_DATA=os.environ.get("LOAD_SAMPLE_DATA", "").lower() in {"1", "true", "yes"},
    )
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    with app.app_context():
        db.create_all()
        if app.config.get("LOAD_SAMPLE_DATA") and Book.query.count() == 0:
            db.session.add_all(Book(**item) for item in SAMPLE_BOOKS)
            db.session.commit()

    @app.get("/")
    def index():
        q = request.args.get("q", "").strip()
        category = request.args.get("category", "").strip()
        query = Book.query.filter_by(status="Available")
        if q:
            query = query.filter(or_(Book.title.ilike(f"%{q}%"), Book.author.ilike(f"%{q}%")))
        if category:
            query = query.filter_by(category=category)
        books = query.order_by(Book.id.desc()).all()
        categories = [row[0] for row in db.session.query(Book.category).distinct().order_by(Book.category).all()]
        return render_template("index.html", books=books, q=q, category=category, categories=categories)

    @app.route("/add", methods=["GET", "POST"])
    def add_book():
        if request.method == "POST":
            required = ["title", "author", "category", "condition", "owner"]
            values = {key: request.form.get(key, "").strip() for key in required}
            if not all(values.values()):
                flash("Please complete all the book details.", "error")
                return render_template("add_book.html")
            book = Book(**values, cover="default.svg")
            db.session.add(book)
            db.session.commit()
            flash("Your book has been added to the collection.", "success")
            return redirect(url_for("index"))
        return render_template("add_book.html")

    @app.post("/request/<int:book_id>")
    def request_exchange(book_id):
        book = db.get_or_404(Book, book_id)
        requester = request.form.get("requester", "").strip()
        message = request.form.get("message", "").strip()
        if not requester:
            flash("Enter your name to request this book.", "error")
        elif requester.casefold() == book.owner.casefold():
            flash("You cannot request your own book.", "error")
        elif book.status != "Available":
            flash("This book is no longer available.", "error")
        elif ExchangeRequest.query.filter_by(book_id=book.id, requester=requester, status="Pending").first():
            flash("You already have a pending request for this book.", "error")
        else:
            db.session.add(ExchangeRequest(book_id=book.id, requester=requester, message=message))
            db.session.commit()
            flash("Exchange request sent.", "success")
        return redirect(url_for("index"))

    @app.get("/requests")
    def requests():
        items = ExchangeRequest.query.order_by(ExchangeRequest.id.desc()).all()
        return render_template("requests.html", items=items)

    @app.post("/requests/<int:request_id>/<action>")
    def update_request(request_id, action):
        item = db.get_or_404(ExchangeRequest, request_id)
        if action not in {"accept", "decline"}:
            flash("That action is not available.", "error")
            return redirect(url_for("requests"))
        if item.status != "Pending":
            flash("This request has already been processed.", "error")
        elif action == "accept":
            item.status = "Accepted"
            item.book.status = "Exchanged"
            for other in item.book.exchange_requests:
                if other.id != item.id and other.status == "Pending":
                    other.status = "Declined"
            db.session.commit()
            flash("Request accepted. The book is now marked as exchanged.", "success")
        else:
            item.status = "Declined"
            db.session.commit()
            flash("Request declined.", "success")
        return redirect(url_for("requests"))

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "").lower() in {"1", "true"})
