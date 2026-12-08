import functools
import re
from typing import Any, Dict, Optional
from flask import g, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db_connection, seed_default_categories

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(email: str) -> bool:
    return bool(email and EMAIL_REGEX.match(email.strip()))


def register_user(
    email: str,
    password: str,
    name: str,
    initial_balance: float = 0.0,
    is_admin: bool = False,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Registers a new user and seeds default categories."""
    clean_email = email.strip().lower()
    clean_name = name.strip()

    if not validate_email(clean_email):
        raise ValueError("Please provide a valid email address.")
    if not password or len(password) < 6:
        raise ValueError("Password must be at least 6 characters long.")
    if not clean_name:
        raise ValueError("Name cannot be empty.")

    try:
        init_balance_float = float(initial_balance)
    except (ValueError, TypeError):
        raise ValueError("Initial balance must be a valid number.")

    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    # Check if user already exists
    cursor.execute("SELECT id FROM users WHERE email = ?", (clean_email,))
    if cursor.fetchone():
        conn.close()
        raise ValueError("An account with this email already exists.")

    password_hash = generate_password_hash(password)

    cursor.execute(
        """
        INSERT INTO users (email, password_hash, name, initial_balance, is_admin)
        VALUES (?, ?, ?, ?, ?)
        """,
        (clean_email, password_hash, clean_name, init_balance_float, 1 if is_admin else 0),
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()

    # Seed default categories for this new user
    seed_default_categories(user_id, db_path=db_path)

    return {
        "id": user_id,
        "email": clean_email,
        "name": clean_name,
        "initial_balance": init_balance_float,
        "is_admin": bool(is_admin),
    }


def authenticate_user(
    email: str, password: str, db_path: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """Validates user credentials and returns user information on success."""
    clean_email = email.strip().lower()
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, email, password_hash, name, initial_balance, is_admin FROM users WHERE email = ?",
        (clean_email,),
    )
    row = cursor.fetchone()
    conn.close()

    if not row or not check_password_hash(row["password_hash"], password):
        return None

    return {
        "id": row["id"],
        "email": row["email"],
        "name": row["name"],
        "initial_balance": float(row["initial_balance"]),
        "is_admin": bool(row["is_admin"]),
    }


def get_user_by_id(user_id: int, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, email, name, initial_balance, is_admin, created_at FROM users WHERE id = ?",
        (user_id,),
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "email": row["email"],
        "name": row["name"],
        "initial_balance": float(row["initial_balance"]),
        "is_admin": bool(row["is_admin"]),
        "created_at": str(row["created_at"]),
    }


def update_initial_balance(
    user_id: int, new_balance: float, db_path: Optional[str] = None
) -> Dict[str, Any]:
    try:
        balance_float = float(new_balance)
    except (ValueError, TypeError):
        raise ValueError("Balance must be a valid number.")

    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET initial_balance = ? WHERE id = ?",
        (balance_float, user_id),
    )
    conn.commit()
    conn.close()
    return get_user_by_id(user_id, db_path=db_path)


def login_required(view):
    """Decorator to protect API routes requiring an authenticated user."""
    @functools.wraps(view)
    def wrapped_view(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            return jsonify({"error": "Unauthorized. Please log in."}), 401
        g.user_id = user_id
        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):
    """Decorator to protect admin-only routes."""
    @functools.wraps(view)
    def wrapped_view(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            return jsonify({"error": "Unauthorized. Please log in."}), 401
        user = get_user_by_id(user_id)
        if not user or not user.get("is_admin"):
            return jsonify({"error": "Forbidden. Admin privileges required."}), 403
        g.user_id = user_id
        g.current_user = user
        return view(*args, **kwargs)

    return wrapped_view
