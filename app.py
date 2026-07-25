from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SECRET_KEY'] = 'dev-secret-key-change-later'

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(200), nullable=False)
    total_copies = db.Column(db.Integer, default=1)
    available_copies = db.Column(db.Integer, default=1)


class BorrowRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    borrow_date = db.Column(db.DateTime, default=datetime.utcnow)
    return_date = db.Column(db.DateTime, nullable=True)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route("/")
def home():
    return "<h1>Library Management System</h1><p><a href='/register'>Register</a> | <a href='/login'>Login</a></p>"


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        existing = User.query.filter_by(username=username).first()
        if existing:
            return render_template("register.html", message="Username already taken.")

        hashed_pw = generate_password_hash(password)
        new_user = User(username=username, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for("login"))

    return render_template("register.html", message="")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for("dashboard"))
        return render_template("login.html", message="Invalid username or password.")

    return render_template("login.html", message="")


@app.route("/dashboard")
@login_required
def dashboard():
    links = "<p><a href='/books'>View Books</a></p><p><a href='/my_books'>My Borrowed Books</a></p>"
    if current_user.is_admin:
        links += "<p><a href='/add_book'>Add Book (Admin)</a></p>"
    links += "<p><a href='/logout'>Logout</a></p>"
    return f"<h1>Welcome, {current_user.username}!</h1>{links}"


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("home"))

@app.route("/add_book", methods=["GET", "POST"])
@login_required
def add_book():
    if not current_user.is_admin:
        return "<p>Access denied. Admins only.</p><a href='/dashboard'>Back</a>"

    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        copies = int(request.form["copies"])

        new_book = Book(title=title, author=author, total_copies=copies, available_copies=copies)
        db.session.add(new_book)
        db.session.commit()
        return render_template("add_book.html", message=f"'{title}' added successfully.")

    return render_template("add_book.html", message="")


@app.route("/books")
@login_required
def books():
    all_books = Book.query.all()
    return render_template("books.html", books=all_books)


@app.route("/borrow/<int:book_id>")
@login_required
def borrow(book_id):
    book = Book.query.get(book_id)
    if book and book.available_copies > 0:
        book.available_copies -= 1
        record = BorrowRecord(user_id=current_user.id, book_id=book.id)
        db.session.add(record)
        db.session.commit()
    return redirect(url_for("books"))


@app.route("/my_books")
@login_required
def my_books():
    records = BorrowRecord.query.filter_by(user_id=current_user.id, return_date=None).all()
    borrowed = []
    for r in records:
        book = Book.query.get(r.book_id)
        borrowed.append({"record_id": r.id, "title": book.title, "author": book.author})
    return render_template("my_books.html", borrowed=borrowed)


@app.route("/return/<int:record_id>")
@login_required
def return_book(record_id):
    record = BorrowRecord.query.get(record_id)
    if record and record.user_id == current_user.id and record.return_date is None:
        record.return_date = datetime.utcnow()
        book = Book.query.get(record.book_id)
        book.available_copies += 1
        db.session.commit()
    return redirect(url_for("my_books"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)