"""app/controllers/encrypt_controller.py"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.services.crypto_service import encrypt_text, encrypt_file


def encrypt_text_handler():
    user_id = int(get_jwt_identity())
    data    = request.get_json() or {}
    try:
        result = encrypt_text(
            user_id=user_id,
            plaintext=data["plaintext"],
            algorithm=data.get("algorithm", "AES-256"),
            key_id=data.get("key_id"),
            label=data.get("label"),
        )
        return jsonify({"message": "Encrypted successfully.", "result": result}), 200
    except KeyError:
        return jsonify({"error": "Missing 'plaintext' field."}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


def encrypt_file_handler():
    user_id = int(get_jwt_identity())
    if "file" not in request.files:
        return jsonify({"error": "No file provided."}), 400
    f         = request.files["file"]
    algorithm = request.form.get("algorithm", "AES-256")
    key_id    = request.form.get("key_id")
    label     = request.form.get("label")
    try:
        result = encrypt_file(
            user_id=user_id,
            file_bytes=f.read(),
            filename=f.filename,
            algorithm=algorithm,
            key_id=int(key_id) if key_id else None,
            label=label,
        )
        return jsonify({"message": "File encrypted successfully.", "result": result}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
