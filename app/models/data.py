"""app/models/data.py"""
from config.database import execute_query


class DataModel:

    @staticmethod
    def create(user_id, key_id, algorithm_id, label, plaintext,
               ciphertext, iv=None, data_type="text", file_name=None) -> int:
        sql = """
            INSERT INTO data (user_id, key_id, algorithm_id, label, plaintext,
                              ciphertext, iv, data_type, file_name)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        return execute_query(sql, (user_id, key_id, algorithm_id, label,
                                   plaintext, ciphertext, iv, data_type, file_name))

    @staticmethod
    def find_by_user(user_id: int) -> list:
        sql = """
            SELECT d.data_id, d.label, d.data_type, d.file_name,
                   d.ciphertext, d.created_at,
                   a.name AS algorithm, k.key_name
            FROM data d
            LEFT JOIN algorithms a ON d.algorithm_id = a.algorithm_id
            LEFT JOIN `keys`     k ON d.key_id       = k.key_id
            WHERE d.user_id = %s
            ORDER BY d.created_at DESC
        """
        return execute_query(sql, (user_id,), fetch="all")

    @staticmethod
    def find_by_id(data_id: int, user_id: int) -> dict | None:
        sql = """
            SELECT d.*, a.name AS algorithm_name, k.key_value, k.key_type,
                   k.public_key, k.algorithm AS key_algorithm
            FROM data d
            LEFT JOIN algorithms a ON d.algorithm_id = a.algorithm_id
            LEFT JOIN `keys`     k ON d.key_id       = k.key_id
            WHERE d.data_id = %s AND d.user_id = %s
        """
        return execute_query(sql, (data_id, user_id), fetch="one")

    @staticmethod
    def get_algorithm_id(name: str) -> int | None:
        row = execute_query(
            "SELECT algorithm_id FROM algorithms WHERE name = %s", (name,), fetch="one"
        )
        return row["algorithm_id"] if row else None
