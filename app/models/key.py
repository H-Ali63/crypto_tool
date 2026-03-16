"""app/models/key.py"""
from config.database import execute_query


class KeyModel:

    @staticmethod
    def create(user_id, key_name, key_value, key_type, algorithm, public_key=None) -> int:
        sql = """
            INSERT INTO `keys` (user_id, key_name, key_value, key_type, algorithm, public_key)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        return execute_query(sql, (user_id, key_name, key_value, key_type, algorithm, public_key))

    @staticmethod
    def find_by_user(user_id: int) -> list:
        return execute_query(
            "SELECT key_id, key_name, key_type, algorithm, created_at FROM `keys` WHERE user_id = %s",
            (user_id,), fetch="all"
        )

    @staticmethod
    def find_by_id(key_id: int, user_id: int) -> dict | None:
        return execute_query(
            "SELECT * FROM `keys` WHERE key_id = %s AND user_id = %s",
            (key_id, user_id), fetch="one"
        )
