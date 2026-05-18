"""
app.py — Flask application factory
    from app import create_app
    app = create_app()
"""

import os
from flask import Flask, render_template
import config
from routes.analyze_route     import analyze_bp
from routes.document360_route import d360_bp


def create_app() -> Flask:
    config.ensure_dirs()
    app = Flask(
        __name__,
        template_folder=config.TEMPLATE_DIR,
        static_folder=os.path.join(config.BASE_DIR, "static"),
    )
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_UPLOAD_BYTES
    app.register_blueprint(analyze_bp)
    app.register_blueprint(d360_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    return app
