# Library Management System

A web-based library management system built with Flask, featuring user authentication, role-based access control, and book borrowing/returning functionality.

## What it does
- User registration and login with secure password hashing
- Two roles: Admin and Member
- Admins can add new books to the library
- Members can view available books, borrow them, and return them
- Tracks borrow history with dates using a relational database

## Tech stack
- Python 3 / Flask
- Flask-SQLAlchemy (database ORM)
- Flask-Login (session/authentication management)
- SQLite (database)
- Werkzeug (password hashing)

## How to run it
1. Clone this repository
2. Install dependencies:
   \`\`\`
   pip install flask flask-sqlalchemy flask-login
   \`\`\`
3. Run the app:
   \`\`\`
   python app.py
   \`\`\`
4. Open `http://127.0.0.1:5000` in your browser

## Database design
- **User**: stores username, hashed password, admin status
- **Book**: title, author, total copies, available copies
- **BorrowRecord**: links users to borrowed books with borrow/return dates

## Possible future improvements
- Search/filter books by title or author
- Due dates and overdue notifications
- Admin dashboard with borrowing statistics