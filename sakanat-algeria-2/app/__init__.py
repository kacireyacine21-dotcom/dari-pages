from flask import Flask
from flask_cors import CORS
from .database import db
from .routes import main as main_routes

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='your_secret_key',
        DATABASE='sqlite:///instance/sakanat.db',
    )

    CORS(app)

    # Initialize the database
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(main_routes)

    return app