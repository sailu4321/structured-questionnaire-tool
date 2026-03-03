# app/__init__.py

import os
from flask import Flask
from .database import db

def create_app():
    app = Flask(__name__)

    # Required for session-based login
    app.config["SECRET_KEY"] = "supersecretkey123"

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    os.makedirs("app/uploads", exist_ok=True)

    from .routes import main
    app.register_blueprint(main)

    with app.app_context():
        db.create_all()

    return app