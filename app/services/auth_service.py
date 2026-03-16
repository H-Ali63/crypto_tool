"""app/services/auth_service.py"""
import bcrypt
from app.models.user import UserModel


def _hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def _check_password(password: str, pw_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), pw_hash.encode())


def register_user(username: str, email: str, password: str) -> dict:
    if UserModel.find_by_username(username):
        raise ValueError("Username already taken.")
    if UserModel.find_by_email(email):
        raise ValueError("Email already registered.")
    pw_hash = _hash_password(password)
    user_id = UserModel.create(username, email, pw_hash)
    return {"user_id": user_id, "username": username, "email": email}


def authenticate_user(username: str, password: str) -> dict:
    user = UserModel.find_by_username(username)
    if not user:
        raise ValueError("Invalid credentials.")
    if not _check_password(password, user["password_hash"]):
        raise ValueError("Invalid credentials.")
    return {"user_id": user["user_id"], "username": user["username"]}