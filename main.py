"""
main.py – Application entry point
"""
import os
from flask import Flask, render_template
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

load_dotenv()

from app.routes import register_blueprints
from config.database import execute_query

def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    # ── Config ─────────────────────────────────────────────────────────────
    app.config["SECRET_KEY"]                  = os.getenv("SECRET_KEY", "dev_secret")
    app.config["JWT_SECRET_KEY"]              = os.getenv("JWT_SECRET_KEY", "dev_jwt_secret")
    app.config["JWT_ACCESS_TOKEN_EXPIRES"]    = 3600          # 1 hour
    app.config["MAX_CONTENT_LENGTH"]          = int(os.getenv("MAX_CONTENT_LENGTH", 16 * 1024 * 1024))
    app.config["JWT_TOKEN_LOCATION"]          = ["headers"]

    # ── Extensions ─────────────────────────────────────────────────────────
    jwt = JWTManager(app)

    # Token blocklist check
    @jwt.token_in_blocklist_loader
    def check_if_revoked(jwt_header, jwt_payload):
        jti = jwt_payload["jti"]
        row = execute_query(
            "SELECT id FROM revoked_tokens WHERE jti = %s", (jti,), fetch="one"
        )
        return row is not None

    # ── Routes ─────────────────────────────────────────────────────────────
    register_blueprints(app)

    # Serve the web UI
    @app.route("/")
    @app.route("/<path:path>")
    def index(path=""):
        return render_template("index.html")

    # Health check
    @app.route("/health")
    def health():
        return {"status": "ok"}, 200

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True, host="0.0.0.0", port=5000)