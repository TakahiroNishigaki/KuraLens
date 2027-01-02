"""
KuraLensのDBを扱う
"""

import sqlite3

from settings import DB_PATH, SCHEMA_PATH


def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_table():
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    connection = connect()
    connection.executescript(schema_sql)
    connection.close()


if __name__ == "__main__":
    create_table()