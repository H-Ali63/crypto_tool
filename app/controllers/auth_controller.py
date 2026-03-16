"""app/controllers/auth_controller.py"""
from flask import request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from app.services.auth_service import register_user, authenticate_user
from config.database import execute_query


def register():
    data = request.get_json() or {}
    try:
        username = data["username"].strip()
        email    = data["email"].strip().lower()
        password = data["password"]
        if len(password) < 6:
            return jsonify({"error": "Password must be at least 6 characters."}), 400
        user = register_user(username, email, password)
        return jsonify({"message": "User registered successfully.", "user": user}), 201
    except KeyError as e:
        return jsonify({"error": f"Missing field: {e}"}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 409


def login():
    data = request.get_json() or {}
    try:
        user  = authenticate_user(data["username"], data["password"])
        token = create_access_token(identity=str(user["user_id"]))
        return jsonify({"access_token": token, "user": user}), 200
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 401


def logout():
    jti = get_jwt()["jti"]
    execute_query(
        "INSERT INTO revoked_tokens (jti) VALUES (%s)", (jti,)
    )
    return jsonify({"message": "Logged out successfully."}), 200
