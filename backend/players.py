from psycopg.rows import dict_row
from database import get_connection

def get_players():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT id, username, created_at
                FROM users
                ORDER BY created_at, id;
            """)

            return cursor.fetchall()

def create_player(username: str):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                INSERT INTO users (username)
                VALUES (%s)
                RETURNING id, username, created_at;
            """, (username,))

            return cursor.fetchone()
