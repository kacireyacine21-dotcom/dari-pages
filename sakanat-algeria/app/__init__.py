from flask import Flask
from .extensions import db, ma
from .routes import main as main_routes

def create_app():
    app = Flask(__name__)
    
    # Load configuration from environment variables or a config file
    app.config.from_object('config.Config')

    # Initialize extensions
    db.init_app(app)
    ma.init_app(app)

    # Register blueprints
    app.register_blueprint(main_routes)

    return app