"""app/controllers/key_controller.py"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.models.key import KeyModel
from app.services.key_service import generate_and_store_key


def generate_key():
    user_id = int(get_jwt_identity())
    data    = request.get_json() or {}
    try:
        result = generate_and_store_key(
            user_id=user_id,
            algorithm=data.get("algorithm", "AES-256"),
            key_name=data.get("key_name"),
        )
        return jsonify({"message": "Key generated.", "key": result}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


def list_keys():
    user_id = int(get_jwt_identity())
    keys    = KeyModel.find_by_user(user_id)
    return jsonify({"keys": keys}), 200


def get_key(key_id: int):
    user_id = int(get_jwt_identity())
    key     = KeyModel.find_by_id(key_id, user_id)
    if not key:
        return jsonify({"error": "Key not found."}), 404
    # Never expose raw key material via API
    safe = {k: v for k, v in key.items() if k not in ("key_value",)}
    return jsonify({"key": safe}), 200
