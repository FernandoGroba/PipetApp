from flask import Flask
import os

def create_app():
    app = Flask(__name__)
    app.secret_key = os.getenv('SECRET_KEY', 'una-clave-muy-secreta')

    from .routes.auth_routes import auth_bp
   
    from .routes.pet_routes import pet_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(pet_bp)


    return app