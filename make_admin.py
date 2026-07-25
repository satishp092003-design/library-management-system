from app import app, db, User

with app.app_context():
    user = User.query.filter_by(username="satishpatil@09102003").first()
    if user:
        user.is_admin = True
        db.session.commit()
        print(f"{user.username} is now admin: {user.is_admin}")
    else:
        print("User not found.")