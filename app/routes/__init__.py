"""app/routes/__init__.py  – register all blueprints"""
from flask import Blueprint
from flask_jwt_extended import jwt_required

from app.controllers import (
    auth_controller,
    encrypt_controller,
    decrypt_controller,
    key_controller,
    data_controller,
)

# ── Auth ──────────────────────────────────────────────────────────────────────
auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")
auth_bp.add_url_rule("/register", view_func=auth_controller.register,  methods=["POST"])
auth_bp.add_url_rule("/login",    view_func=auth_controller.login,     methods=["POST"])
auth_bp.add_url_rule("/logout",   view_func=jwt_required()(auth_controller.logout), methods=["POST"])

# ── Encrypt ───────────────────────────────────────────────────────────────────
enc_bp = Blueprint("encrypt", __name__, url_prefix="/api/encrypt")
enc_bp.add_url_rule("/text", view_func=jwt_required()(encrypt_controller.encrypt_text_handler), methods=["POST"])
enc_bp.add_url_rule("/file", view_func=jwt_required()(encrypt_controller.encrypt_file_handler), methods=["POST"])

# ── Decrypt ───────────────────────────────────────────────────────────────────
dec_bp = Blueprint("decrypt", __name__, url_prefix="/api/decrypt")
dec_bp.add_url_rule("/text", view_func=jwt_required()(decrypt_controller.decrypt_text_handler), methods=["POST"])
dec_bp.add_url_rule("/file", view_func=jwt_required()(decrypt_controller.decrypt_file_handler), methods=["POST"])

# ── Keys ──────────────────────────────────────────────────────────────────────
key_bp = Blueprint("keys", __name__, url_prefix="/api/keys")
key_bp.add_url_rule("",         view_func=jwt_required()(key_controller.list_keys),   methods=["GET"])
key_bp.add_url_rule("/generate",view_func=jwt_required()(key_controller.generate_key),methods=["POST"])
key_bp.add_url_rule("/<int:key_id>", view_func=jwt_required()(key_controller.get_key),methods=["GET"])

# ── Data ──────────────────────────────────────────────────────────────────────
data_bp = Blueprint("data", __name__, url_prefix="/api/data")
data_bp.add_url_rule("",              view_func=jwt_required()(data_controller.list_data), methods=["GET"])
data_bp.add_url_rule("/<int:data_id>",view_func=jwt_required()(data_controller.get_data),  methods=["GET"])


def register_blueprints(app):
    for bp in (auth_bp, enc_bp, dec_bp, key_bp, data_bp):
        app.register_blueprint(bp)
