import os
import sqlite3
from typing import Any, Dict, Optional

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.db")

DEFAULT_CATEGORIES = [
    # Expense categories
    ("Groceries", "EXPENSE", "#10b981", "shopping-cart"),
    ("Food & Dining", "EXPENSE", "#f97316", "utensils"),
    ("Housing & Rent", "EXPENSE", "#6366f1", "home"),
    ("Utilities", "EXPENSE", "#06b6d4", "zap"),
    ("Transportation", "EXPENSE", "#3b82f6", "car"),
    ("Entertainment", "EXPENSE", "#ec4899", "film"),
    ("Health & Medical", "EXPENSE", "#ef4444", "heart-pulse"),
    ("Shopping", "EXPENSE", "#8b5cf6", "shopping-bag"),
    ("Financial Fees & Charges", "EXPENSE", "#f43f5e", "receipt"),
    ("Miscellaneous", "EXPENSE", "#64748b", "tag"),
    # Credit categories
    ("Salary", "CREDIT", "#16a34a", "banknote"),
    ("Freelance & Business", "CREDIT", "#059669", "briefcase"),
    ("Investments", "CREDIT", "#2563eb", "trending-up"),
    ("Gifts & Refunds", "CREDIT", "#9333ea", "gift"),
    ("Other Income", "CREDIT", "#475569", "plus-circle"),
]

DEFAULT_APP_SETTINGS = {
    "admin_theme_color": "#6366f1",
    "admin_font_color": "#f9fafb",
    "admin_theme_mode": "dark",
    "cash_advance_fee_pct": "2.5",
    "cash_advance_min_fee": "250.0",
}


def get_db_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """Creates and returns a connection to the SQLite database."""
    target_path = db_path if db_path is not None else DEFAULT_DB_PATH
    conn = sqlite3.connect(target_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Optional[str] = None) -> None:
    """Initializes tables and migrations in the SQLite database."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            name TEXT NOT NULL,
            initial_balance REAL NOT NULL DEFAULT 0.0,
            is_admin INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('EXPENSE', 'CREDIT')),
            color TEXT NOT NULL DEFAULT '#64748b',
            icon TEXT NOT NULL DEFAULT 'tag',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(user_id, name, type)
        );

        CREATE TABLE IF NOT EXISTS credit_cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            card_name TEXT NOT NULL,
            issuer TEXT NOT NULL,
            last_four TEXT NOT NULL,
            credit_limit REAL NOT NULL CHECK(credit_limit > 0),
            statement_closing_day INTEGER NOT NULL CHECK(statement_closing_day BETWEEN 1 AND 31),
            payment_due_day INTEGER NOT NULL CHECK(payment_due_day BETWEEN 1 AND 31),
            cash_advance_fee_pct REAL NOT NULL DEFAULT 2.5,
            cash_advance_min_fee REAL NOT NULL DEFAULT 250.0,
            color TEXT NOT NULL DEFAULT '#6366f1',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category_id INTEGER NOT NULL,
            card_id INTEGER,
            type TEXT NOT NULL CHECK(type IN ('EXPENSE', 'CREDIT')),
            amount REAL NOT NULL CHECK(amount > 0),
            description TEXT NOT NULL,
            date TEXT NOT NULL,
            is_cash_advance INTEGER NOT NULL DEFAULT 0,
            cash_advance_fee REAL NOT NULL DEFAULT 0.0,
            cash_advance_dest TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE RESTRICT,
            FOREIGN KEY (card_id) REFERENCES credit_cards(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS app_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_transactions_user_date ON transactions(user_id, date);
        CREATE INDEX IF NOT EXISTS idx_transactions_user_cat ON transactions(user_id, category_id);
    """)

    # Check and run non-destructive schema migrations
    cursor.execute("PRAGMA table_info(users);")
    user_cols = [col[1] for col in cursor.fetchall()]
    if "is_admin" not in user_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0;")

    cursor.execute("PRAGMA table_info(transactions);")
    tx_cols = [col[1] for col in cursor.fetchall()]
    if "card_id" not in tx_cols:
        cursor.execute("ALTER TABLE transactions ADD COLUMN card_id INTEGER;")
    if "is_cash_advance" not in tx_cols:
        cursor.execute("ALTER TABLE transactions ADD COLUMN is_cash_advance INTEGER NOT NULL DEFAULT 0;")
    if "cash_advance_fee" not in tx_cols:
        cursor.execute("ALTER TABLE transactions ADD COLUMN cash_advance_fee REAL NOT NULL DEFAULT 0.0;")
    if "cash_advance_dest" not in tx_cols:
        cursor.execute("ALTER TABLE transactions ADD COLUMN cash_advance_dest TEXT;")

    # Safe index creation after migration columns exist
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_transactions_card ON transactions(card_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cards_user ON credit_cards(user_id);")

    # Populate default system settings if not already present
    for key, val in DEFAULT_APP_SETTINGS.items():
        cursor.execute(
            "INSERT OR IGNORE INTO app_settings (key, value) VALUES (?, ?);",
            (key, val),
        )

    conn.commit()
    conn.close()


def get_app_settings(db_path: Optional[str] = None) -> Dict[str, str]:
    """Retrieves all global application settings."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT key, value FROM app_settings;")
    rows = cursor.fetchall()
    conn.close()
    settings = dict(DEFAULT_APP_SETTINGS)
    for row in rows:
        settings[row["key"]] = row["value"]
    return settings


def update_app_settings(settings: Dict[str, Any], db_path: Optional[str] = None) -> Dict[str, str]:
    """Updates global application settings (admin-controlled)."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    for key, val in settings.items():
        cursor.execute(
            """
            INSERT INTO app_settings (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = CURRENT_TIMESTAMP;
            """,
            (key, str(val)),
        )
    conn.commit()
    conn.close()
    return get_app_settings(db_path)


def seed_default_categories(user_id: int, db_path: Optional[str] = None) -> None:
    """Seeds the standard default categories for a newly created user."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    for name, cat_type, color, icon in DEFAULT_CATEGORIES:
        cursor.execute(
            """
            INSERT OR IGNORE INTO categories (user_id, name, type, color, icon)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, name, cat_type, color, icon),
        )
    conn.commit()
    conn.close()
