from flask import Flask
import os

def create_app():
    app = Flask(__name__)
    app.secret_key = os.getenv('SECRET_KEY', 'una-clave-muy-secreta')

    from .routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp)

    return app