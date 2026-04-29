from flask import Flask
from flask_cors import CORS
from main.config.config import Config
from main.extension import db, bcrypt, migrate
from main.config.routes import register_routes
from main.extension.mail import init_mail
from dotenv import load_dotenv
        
load_dotenv()  

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)

    db.init_app(app)
    bcrypt.init_app(app)
    migrate.init_app(app, db, compare_type=True)
    
    init_mail(app)

    register_routes(app)

    with app.app_context():
        db.create_all()

    return app
