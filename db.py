"""Database connection and two small helpers used by the whole app."""
import os
from contextlib import contextmanager

import mysql.connector


@contextmanager
def open_cursor():
    """Open a connection, commit if all goes well, otherwise roll back."""
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        # Set DB_PASSWORD, or type your MySQL password as the second value.
        password=os.getenv("DB_PASSWORD", "Password111"),
        database="service_centre_db",
    )
    cursor = connection.cursor(dictionary=True)
    try:
        yield cursor
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def fetch(sql, values=()):
    with open_cursor() as cursor:
        cursor.execute(sql, values)
        return cursor.fetchall()


def execute(sql, values=()):
    with open_cursor() as cursor:
        cursor.execute(sql, values)
