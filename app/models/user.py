"""app/models/user.py"""
from config.database import execute_query


class UserModel:

    @staticmethod
    def create(username: str, email: str, password_hash: str) -> int:
        sql = """
            INSERT INTO users (username, email, password_hash)
            VALUES (%s, %s, %s)
        """
        return execute_query(sql, (username, email, password_hash))

    @staticmethod
    def find_by_username(username: str) -> dict | None:
        return execute_query(
            "SELECT * FROM users WHERE username = %s", (username,), fetch="one"
        )

    @staticmethod
    def find_by_email(email: str) -> dict | None:
        return execute_query(
            "SELECT * FROM users WHERE email = %s", (email,), fetch="one"
        )

    @staticmethod
    def find_by_id(user_id: int) -> dict | None:
        return execute_query(
            "SELECT user_id, username, email, created_at FROM users WHERE user_id = %s",
            (user_id,), fetch="one"
        )
