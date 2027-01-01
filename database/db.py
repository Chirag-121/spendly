import sqlite3
from datetime import date
from pathlib import Path

from werkzeug.security import generate_password_hash

# db.py lives in database/, so this resolves to database/spendly.db
DB_PATH = Path(__file__).resolve().parent / "spendly.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                amount REAL NOT NULL,
                category TEXT NOT NULL CHECK (category IN (
                    'Food', 'Transport', 'Bills', 'Health',
                    'Entertainment', 'Shopping', 'Other'
                )),
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.commit()
    finally:
        conn.close()


def seed_db():
    conn = get_db()
    try:
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
            return

        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@spendly.com", generate_password_hash("demo123")),
        )
        user_id = cursor.lastrowid

        samples = [
            (1, 25.50, "Food", "Lunch with colleagues"),
            (3, 15.00, "Transport", "Bus pass"),
            (5, 85.00, "Bills", "Electricity"),
            (8, 40.00, "Health", "Pharmacy"),
            (11, 60.00, "Entertainment", "Movie tickets"),
            (14, 120.00, "Shopping", "New headphones"),
            (18, 18.00, "Other", "Gift"),
            (22, 30.00, "Food", "Groceries"),
        ]
        today = date.today()
        rows = [
            # Clamp to today so no expense is dated in the future
            (user_id, amount, category,
             today.replace(day=min(day, today.day)).isoformat(), description)
            for day, amount, category, description in samples
        ]
        conn.executemany(
            "INSERT INTO expenses (user_id, amount, category, date, description) "
            "VALUES (?, ?, ?, ?, ?)",
            rows,
        )
        conn.commit()
    finally:
        conn.close()