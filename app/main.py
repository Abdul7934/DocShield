from __future__ import annotations

from flask import Flask

from app.auth import auth
from app.config import SECRET_KEY, MAX_CONTENT_LENGTH_MB, UPLOAD_FOLDER
from app.db import init_db
from app.routes.web import web
from app.utils.logger import log_system_event


def create_app() -> Flask:
    app = Flask(__name__)
    
    # Configuration
    app.config["SECRET_KEY"] = SECRET_KEY
    app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH_MB * 1024 * 1024
    app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
    
    # Initialize database
    with app.app_context():
        init_db()
        log_system_event("Application started")
    
    # Register blueprints
    app.register_blueprint(auth, url_prefix="/auth")
    app.register_blueprint(web)
    
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5001, debug=True) 