from flask import Flask
from .config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # --- Registro de Blueprints ---

    from .routes.auth_routes import auth_bp
    from .routes.pet_routes import pet_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(pet_bp)

    return app
