"""
config/database.py – MySQL connection helper (PyMySQL)
"""
import os
import pymysql
import pymysql.cursors
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Return a new PyMySQL connection using env variables."""
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "crypto_tool"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )


def execute_query(sql: str, params=None, fetch: str = "none"):
    """
    Utility to run a query and return results.
    fetch: 'one' | 'all' | 'none'
    Returns lastrowid for INSERT when fetch='none'.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            if fetch == "one":
                result = cur.fetchone()
            elif fetch == "all":
                result = cur.fetchall()
            else:
                conn.commit()
                result = cur.lastrowid
        return result
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
