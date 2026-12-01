"""SQLite database helpers for Spendly."""

from __future__ import annotations

import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE = PROJECT_ROOT / "expense_tracker.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    category TEXT NOT NULL,
    expense_date TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_expenses_user_date
    ON expenses (user_id, expense_date);
"""


def _database_path(database: str | Path | None = None) -> str:
    return str(Path(database) if database is not None else DEFAULT_DATABASE)


def get_db(database: str | Path | None = None) -> sqlite3.Connection:
    """Return a configured SQLite connection.

    When called inside a Flask application context, the connection is cached on
    ``flask.g`` and closed by the application's teardown handler. Outside Flask,
    the caller owns the returned connection and must close it.
    """
    try:
        from flask import current_app, g, has_app_context

        in_flask = has_app_context()
    except (ImportError, RuntimeError):
        in_flask = False

    if in_flask:
        if database is not None:
            path = _database_path(database)
        else:
            path = _database_path(current_app.config.get("DATABASE"))
        if "db" not in g:
            g.db = _connect(path)
        return g.db

    return _connect(_database_path(database))


def _connect(database: str) -> sqlite3.Connection:
    connection = sqlite3.connect(database, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _close_if_standalone(connection: sqlite3.Connection, database: str | Path | None) -> None:
    """Close a connection when a helper was called outside Flask."""
    try:
        from flask import has_app_context

        in_flask = has_app_context()
    except ImportError:
        in_flask = False

    if database is not None or not in_flask:
        connection.close()


def init_db(database: str | Path | None = None) -> None:
    """Create the database schema, safely repeating existing definitions."""
    connection = get_db(database)
    try:
        connection.executescript(SCHEMA)
        connection.commit()
    finally:
        _close_if_standalone(connection, database)


def create_user(name: str, email: str, password_hash: str) -> int:
    """Create a user and return the new user's ID."""
    connection = get_db()
    cursor = connection.execute(
        """
        INSERT INTO users (name, email, password_hash)
        VALUES (?, ?, ?)
        """,
        (name, email, password_hash),
    )
    connection.commit()
    return cursor.lastrowid


def get_user_by_email(email: str) -> sqlite3.Row | None:
    """Return the user matching an email address, if one exists."""
    connection = get_db()
    return connection.execute(
        "SELECT id, name, email, password_hash FROM users WHERE email = ?",
        (email,),
    ).fetchone()


def get_user_by_id(user_id: int) -> sqlite3.Row | None:
    """Return the user matching an ID, if one exists."""
    connection = get_db()
    return connection.execute(
        "SELECT id, name, email FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()


def seed_db(database: str | Path | None = None) -> None:
    """Insert repeatable development data without duplicating existing rows."""
    from werkzeug.security import generate_password_hash

    connection = get_db(database)
    try:
        connection.execute(
            """
            INSERT OR IGNORE INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            ("Demo User", "demo@spendly.test", generate_password_hash("demo-password")),
        )
        user = connection.execute(
            "SELECT id FROM users WHERE email = ?", ("demo@spendly.test",)
        ).fetchone()
        if user is None:
            raise RuntimeError("Unable to create or retrieve the development user")

        connection.executemany(
            """
            INSERT INTO expenses (user_id, amount, category, expense_date, description)
            SELECT ?, ?, ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1 FROM expenses
                WHERE user_id = ? AND amount = ? AND category = ?
                  AND expense_date = ? AND description IS ?
            )
            """,
            [
                (user["id"], 450.0, "Food", "2026-11-01", "Groceries", user["id"], 450.0, "Food", "2026-11-01", "Groceries"),
                (user["id"], 1200.0, "Transport", "2026-11-05", "Monthly pass", user["id"], 1200.0, "Transport", "2026-11-05", "Monthly pass"),
                (user["id"], 899.0, "Utilities", "2026-11-10", "Internet bill", user["id"], 899.0, "Utilities", "2026-11-10", "Internet bill"),
                (user["id"], 650.0, "Entertainment", "2026-11-12", "Movie tickets", user["id"], 650.0, "Entertainment", "2026-11-12", "Movie tickets"),
                (user["id"], 1800.0, "Shopping", "2026-11-15", "Winter clothing", user["id"], 1800.0, "Shopping", "2026-11-15", "Winter clothing"),
                (user["id"], 300.0, "Health", "2026-11-18", "Pharmacy", user["id"], 300.0, "Health", "2026-11-18", "Pharmacy"),
                (user["id"], 2500.0, "Education", "2026-11-22", "Online course", user["id"], 2500.0, "Education", "2026-11-22", "Online course"),
                (user["id"], 500.0, "Other", "2026-11-25", "Gift", user["id"], 500.0, "Other", "2026-11-25", "Gift"),
            ],
        )
        connection.commit()
    finally:
        _close_if_standalone(connection, database)
