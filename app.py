# app.py
from flask import Flask
from models import db, init_db
from auth_controller import auth_bp
from film_controller import film_bp
from review_controller import review_bp
from recommendation_controller import rec_bp
from admin_controller import admin_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "change-this-secret"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///filmverse.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    # Register blueprints (MVC controllers)
    app.register_blueprint(auth_bp)
    app.register_blueprint(film_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(rec_bp)
    app.register_blueprint(admin_bp)

    @app.cli.command("init-db")
    def init_db_command():
        """Initialize the database and seed sample films."""
        init_db(app)
        print("Database initialized and seeded.")

    return app


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        init_db(app)   
    app.run(debug=True)
