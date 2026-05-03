import os
import sys
import psycopg2
from decouple import config
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def reset():
    conn = psycopg2.connect(
        dbname=config("DB_NAME", default="rasad_db"),
        user=config("DB_USER", default="postgres"),
        password=config("DB_PASSWORD", default="12345678"),
        host=config("DB_HOST", default="127.0.0.1"),
        port=config("DB_PORT", default="5432"),
    )
    conn.autocommit = True
    cursor = conn.cursor()
    cursor.execute("DROP SCHEMA public CASCADE;")
    cursor.execute("CREATE SCHEMA public;")
    print("Database schema dropped and recreated successfully.")
    cursor.close()
    conn.close()

if __name__ == "__main__":
    reset()
