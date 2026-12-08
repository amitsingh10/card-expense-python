from datetime import date, datetime, timedelta
import calendar
import re
from typing import Any, Dict, List, Optional, Tuple

from database import get_db_connection


def get_user_categories(
    user_id: int, cat_type: Optional[str] = None, db_path: Optional[str] = None
) -> List[Dict[str, Any]]:
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    if cat_type:
        cursor.execute(
            """
            SELECT id, name, type, color, icon
            FROM categories
            WHERE user_id = ? AND type = ?
            ORDER BY name ASC
            """,
            (user_id, cat_type.upper()),
        )
    else:
        cursor.execute(
            """
            SELECT id, name, type, color, icon
            FROM categories
            WHERE user_id = ?
            ORDER BY type DESC, name ASC
            """,
            (user_id,),
        )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_category_by_id(
    category_id: int, user_id: int, db_path: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, user_id, name, type, color, icon FROM categories WHERE id = ? AND user_id = ?",
        (category_id, user_id),
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def create_category(
    user_id: int,
    name: str,
    cat_type: str,
    color: str = "#64748b",
    icon: str = "tag",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    clean_name = name.strip()
    clean_type = cat_type.upper()
    if not clean_name:
        raise ValueError("Category name cannot be empty.")
    if clean_type not in ("EXPENSE", "CREDIT"):
        raise ValueError("Category type must be EXPENSE or CREDIT.")

    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO categories (user_id, name, type, color, icon)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, clean_name, clean_type, color, icon),
    )
    cat_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return {
        "id": cat_id,
        "name": clean_name,
        "type": clean_type,
        "color": color,
        "icon": icon,
    }


def validate_date(date_str: str) -> str:
    """Ensures date is in YYYY-MM-DD format."""
    try:
        parsed = datetime.strptime(date_str.strip(), "%Y-%m-%d").date()
        return parsed.strftime("%Y-%m-%d")
    except Exception:
        raise ValueError("Invalid date format. Expected YYYY-MM-DD.")


def create_transaction(
    user_id: int,
    category_id: int,
    t_type: str,
    amount: float,
    description: str,
    date_str: str,
    card_id: Optional[int] = None,
    is_cash_advance: int = 0,
    cash_advance_fee: float = 0.0,
    cash_advance_dest: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    clean_type = t_type.upper().strip()
    if clean_type not in ("EXPENSE", "CREDIT"):
        raise ValueError("Transaction type must be 'EXPENSE' or 'CREDIT'.")

    try:
        amt_float = float(amount)
    except (ValueError, TypeError):
        raise ValueError("Amount must be a valid number.")

    if amt_float <= 0:
        raise ValueError("Amount must be strictly greater than 0.")

    clean_desc = (description or "").strip()
    if not clean_desc:
        raise ValueError("Description is required.")

    valid_date = validate_date(date_str)

    # Verify category ownership
    category = get_category_by_id(category_id, user_id, db_path=db_path)
    if not category:
        raise ValueError("Category not found or does not belong to the user.")

    if category["type"] != clean_type:
        raise ValueError(
            f"Category '{category['name']}' is of type {category['type']}, which does not match transaction type {clean_type}."
        )

    # Verify card ownership if card_id provided
    card_info = None
    if card_id:
        card_info = get_credit_card_by_id(card_id, user_id, db_path=db_path)
        if not card_info:
            raise ValueError("Credit card not found or does not belong to the user.")

    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO transactions (
            user_id, category_id, card_id, type, amount, description, date,
            is_cash_advance, cash_advance_fee, cash_advance_dest
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            category_id,
            card_id,
            clean_type,
            round(amt_float, 2),
            clean_desc,
            valid_date,
            1 if is_cash_advance else 0,
            round(float(cash_advance_fee or 0.0), 2),
            cash_advance_dest,
        ),
    )
    t_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {
        "id": t_id,
        "user_id": user_id,
        "category_id": category_id,
        "category_name": category["name"],
        "category_color": category["color"],
        "category_icon": category["icon"],
        "card_id": card_id,
        "card_name": card_info["card_name"] if card_info else None,
        "card_last_four": card_info["last_four"] if card_info else None,
        "card_issuer": card_info["issuer"] if card_info else None,
        "type": clean_type,
        "amount": round(amt_float, 2),
        "description": clean_desc,
        "date": valid_date,
        "is_cash_advance": bool(is_cash_advance),
        "cash_advance_fee": round(float(cash_advance_fee or 0.0), 2),
        "cash_advance_dest": cash_advance_dest,
    }


def get_transactions(
    user_id: int,
    filter_type: Optional[str] = None,
    category_id: Optional[int] = None,
    card_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 200,
    offset: int = 0,
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    conditions = ["t.user_id = ?"]
    params: List[Any] = [user_id]

    if filter_type and filter_type.upper() in ("EXPENSE", "CREDIT"):
        conditions.append("t.type = ?")
        params.append(filter_type.upper())

    if category_id:
        conditions.append("t.category_id = ?")
        params.append(category_id)

    if card_id:
        conditions.append("t.card_id = ?")
        params.append(card_id)

    if start_date:
        conditions.append("t.date >= ?")
        params.append(validate_date(start_date))

    if end_date:
        conditions.append("t.date <= ?")
        params.append(validate_date(end_date))

    if search and search.strip():
        conditions.append("t.description LIKE ?")
        params.append(f"%{search.strip()}%")

    query = f"""
        SELECT 
            t.id,
            t.user_id,
            t.category_id,
            t.card_id,
            t.type,
            t.amount,
            t.description,
            t.date,
            t.is_cash_advance,
            t.cash_advance_fee,
            t.cash_advance_dest,
            t.created_at,
            c.name AS category_name,
            c.color AS category_color,
            c.icon AS category_icon,
            cc.card_name,
            cc.issuer AS card_issuer,
            cc.last_four AS card_last_four
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        LEFT JOIN credit_cards cc ON t.card_id = cc.id
        WHERE {' AND '.join(conditions)}
        ORDER BY t.date DESC, t.id DESC
        LIMIT ? OFFSET ?
    """
    params.extend([limit, offset])

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def delete_transaction(
    transaction_id: int, user_id: int, db_path: Optional[str] = None
) -> bool:
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM transactions WHERE id = ? AND user_id = ?",
        (transaction_id, user_id),
    )
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def calculate_date_range(period: str, ref_date: Optional[date] = None) -> Tuple[Optional[str], Optional[str]]:
    """Calculates start and end dates (YYYY-MM-DD) for weekly or monthly period presets."""
    today = ref_date or date.today()

    if period == "week":
        # Monday to Sunday of the current week
        start = today - timedelta(days=today.weekday())
        end = start + timedelta(days=6)
        return start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")

    elif period == "month":
        # 1st to last day of current month
        start = today.replace(day=1)
        _, last_day = calendar.monthrange(today.year, today.month)
        end = today.replace(day=last_day)
        return start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")

    elif period == "last_month":
        # 1st to last day of previous month
        first_of_this_month = today.replace(day=1)
        last_day_prev = first_of_this_month - timedelta(days=1)
        start = last_day_prev.replace(day=1)
        return start.strftime("%Y-%m-%d"), last_day_prev.strftime("%Y-%m-%d")

    elif period == "all":
        return None, None

    return None, None


def get_financial_summary(
    user_id: int,
    period: str = "month",
    custom_start: Optional[str] = None,
    custom_end: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Computes opening balance, total credits, total expenses, closing balance,
    category distribution, and timeline breakdown for the user in the selected period.
    """
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    # 1. Fetch user initial baseline balance
    cursor.execute("SELECT initial_balance FROM users WHERE id = ?", (user_id,))
    user_row = cursor.fetchone()
    if not user_row:
        conn.close()
        raise ValueError("User not found.")
    initial_balance = float(user_row["initial_balance"])

    # Determine date boundaries
    if period == "custom" and custom_start and custom_end:
        start_date = validate_date(custom_start)
        end_date = validate_date(custom_end)
    else:
        start_date, end_date = calculate_date_range(period)

    # 2. Calculate Opening Balance:
    # Initial balance + all prior credits - all prior expenses strictly before start_date
    if start_date:
        cursor.execute(
            """
            SELECT 
                COALESCE(SUM(CASE WHEN type = 'CREDIT' THEN amount ELSE 0 END), 0) AS prior_credits,
                COALESCE(SUM(CASE WHEN type = 'EXPENSE' THEN amount ELSE 0 END), 0) AS prior_expenses
            FROM transactions
            WHERE user_id = ? AND date < ?
            """,
            (user_id, start_date),
        )
        prior_row = cursor.fetchone()
        prior_credits = float(prior_row["prior_credits"])
        prior_expenses = float(prior_row["prior_expenses"])
        opening_balance = initial_balance + prior_credits - prior_expenses
    else:
        # All time
        prior_credits = 0.0
        prior_expenses = 0.0
        opening_balance = initial_balance

    # 3. Calculate Period Totals (Credits & Expenses within the period)
    period_conditions_bare = ["user_id = ?"]
    period_conditions_t = ["t.user_id = ?"]
    period_params: List[Any] = [user_id]

    if start_date:
        period_conditions_bare.append("date >= ?")
        period_conditions_t.append("t.date >= ?")
        period_params.append(start_date)
    if end_date:
        period_conditions_bare.append("date <= ?")
        period_conditions_t.append("t.date <= ?")
        period_params.append(end_date)

    where_bare = " AND ".join(period_conditions_bare)
    where_t = " AND ".join(period_conditions_t)

    cursor.execute(
        f"""
        SELECT 
            COALESCE(SUM(CASE WHEN type = 'CREDIT' THEN amount ELSE 0 END), 0) AS total_credits,
            COALESCE(SUM(CASE WHEN type = 'EXPENSE' THEN amount ELSE 0 END), 0) AS total_expenses,
            COUNT(CASE WHEN type = 'CREDIT' THEN 1 END) AS count_credits,
            COUNT(CASE WHEN type = 'EXPENSE' THEN 1 END) AS count_expenses
        FROM transactions
        WHERE {where_bare}
        """,
        period_params,
    )
    period_row = cursor.fetchone()
    total_credits = float(period_row["total_credits"])
    total_expenses = float(period_row["total_expenses"])
    count_credits = int(period_row["count_credits"])
    count_expenses = int(period_row["count_expenses"])

    # 4. Closing Balance
    closing_balance = opening_balance + total_credits - total_expenses
    net_savings = total_credits - total_expenses

    # 5. Category breakdown for expenses within the period
    cursor.execute(
        f"""
        SELECT 
            c.id AS category_id,
            c.name AS category_name,
            c.color AS category_color,
            c.icon AS category_icon,
            SUM(t.amount) AS total_amount,
            COUNT(t.id) AS transaction_count
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE {where_t} AND t.type = 'EXPENSE'
        GROUP BY c.id, c.name, c.color, c.icon
        ORDER BY total_amount DESC
        """,
        period_params,
    )
    category_rows = cursor.fetchall()
    category_breakdown = [
        {
            "category_id": row["category_id"],
            "name": row["category_name"],
            "color": row["category_color"],
            "icon": row["category_icon"],
            "total": round(float(row["total_amount"]), 2),
            "percentage": round((float(row["total_amount"]) / total_expenses * 100), 1)
            if total_expenses > 0
            else 0,
            "count": int(row["transaction_count"]),
        }
        for row in category_rows
    ]

    # 6. Timeline data: Group spending & income by date for the dashboard chart
    cursor.execute(
        f"""
        SELECT 
            date,
            COALESCE(SUM(CASE WHEN type = 'EXPENSE' THEN amount ELSE 0 END), 0) AS expenses,
            COALESCE(SUM(CASE WHEN type = 'CREDIT' THEN amount ELSE 0 END), 0) AS credits
        FROM transactions
        WHERE {where_bare}
        GROUP BY date
        ORDER BY date ASC
        """,
        period_params,
    )
    timeline_rows = cursor.fetchall()
    timeline = [
        {
            "date": row["date"],
            "expenses": round(float(row["expenses"]), 2),
            "credits": round(float(row["credits"]), 2),
        }
        for row in timeline_rows
    ]

    conn.close()

    return {
        "period": period,
        "start_date": start_date,
        "end_date": end_date,
        "initial_baseline_balance": round(initial_balance, 2),
        "opening_balance": round(opening_balance, 2),
        "total_credits": round(total_credits, 2),
        "total_expenses": round(total_expenses, 2),
        "closing_balance": round(closing_balance, 2),
        "net_change": round(net_savings, 2),
        "count_credits": count_credits,
        "count_expenses": count_expenses,
        "category_breakdown": category_breakdown,
        "timeline": timeline,
    }


def get_admin_system_metrics(db_path: Optional[str] = None) -> Dict[str, Any]:
    """Computes system-wide aggregate metrics for the admin panel."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS total_users FROM users;")
    total_users = cursor.fetchone()["total_users"]

    cursor.execute("SELECT COUNT(*) AS total_transactions FROM transactions;")
    total_transactions = cursor.fetchone()["total_transactions"]

    cursor.execute(
        """
        SELECT 
            COALESCE(SUM(CASE WHEN type = 'CREDIT' THEN amount ELSE 0 END), 0) AS total_credits_volume,
            COALESCE(SUM(CASE WHEN type = 'EXPENSE' THEN amount ELSE 0 END), 0) AS total_expenses_volume
        FROM transactions;
        """
    )
    vol_row = cursor.fetchone()
    total_credits_vol = float(vol_row["total_credits_volume"])
    total_expenses_vol = float(vol_row["total_expenses_volume"])

    cursor.execute("SELECT COUNT(*) AS total_categories FROM categories;")
    total_categories = cursor.fetchone()["total_categories"]

    conn.close()

    return {
        "total_users": total_users,
        "total_transactions": total_transactions,
        "total_credits_volume": round(total_credits_vol, 2),
        "total_expenses_volume": round(total_expenses_vol, 2),
        "total_categories": total_categories,
    }


def get_all_users_for_admin(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """Returns all registered users with their transaction statistics for administration."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT 
            u.id,
            u.email,
            u.name,
            u.initial_balance,
            u.is_admin,
            u.created_at,
            COUNT(t.id) AS transaction_count,
            COALESCE(SUM(CASE WHEN t.type = 'EXPENSE' THEN t.amount ELSE 0 END), 0) AS total_expenses,
            COALESCE(SUM(CASE WHEN t.type = 'CREDIT' THEN t.amount ELSE 0 END), 0) AS total_credits
        FROM users u
        LEFT JOIN transactions t ON u.id = t.user_id
        GROUP BY u.id
        ORDER BY u.id ASC;
        """
    )
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": row["id"],
            "email": row["email"],
            "name": row["name"],
            "initial_balance": float(row["initial_balance"]),
            "is_admin": bool(row["is_admin"]),
            "created_at": str(row["created_at"]),
            "transaction_count": int(row["transaction_count"]),
            "total_expenses": round(float(row["total_expenses"]), 2),
            "total_credits": round(float(row["total_credits"]), 2),
        }
        for row in rows
    ]


def delete_user_by_admin(
    target_user_id: int, admin_user_id: int, db_path: Optional[str] = None
) -> bool:
    """Deletes a user account and associated records (prevents self-deletion)."""
    if target_user_id == admin_user_id:
        raise ValueError("Admins cannot delete their own account.")

    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (target_user_id,))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def toggle_user_admin_role(
    target_user_id: int, admin_user_id: int, db_path: Optional[str] = None
) -> Dict[str, Any]:
    """Toggles the admin role of a user (prevents demoting oneself)."""
    if target_user_id == admin_user_id:
        raise ValueError("You cannot change your own admin status.")

    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, is_admin FROM users WHERE id = ?", (target_user_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        raise ValueError("User not found.")

    new_role = 0 if row["is_admin"] else 1
    cursor.execute("UPDATE users SET is_admin = ? WHERE id = ?", (new_role, target_user_id))
    conn.commit()
    conn.close()

    return {"user_id": target_user_id, "is_admin": bool(new_role)}


# --------------------------------------------------------------------------
# Credit Card Operations & Bill Analysis
# --------------------------------------------------------------------------
def create_credit_card(
    user_id: int,
    card_name: str,
    issuer: str,
    last_four: str,
    credit_limit: float,
    statement_closing_day: int,
    payment_due_day: int,
    cash_advance_fee_pct: float = 2.5,
    cash_advance_min_fee: float = 250.0,
    color: str = "#6366f1",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    clean_name = (card_name or "").strip()
    clean_issuer = (issuer or "").strip()
    clean_four = (last_four or "").strip()

    if not clean_name:
        raise ValueError("Card name/label is required.")
    if not clean_issuer:
        raise ValueError("Card issuer is required.")
    if not re.match(r"^\d{4}$", clean_four):
        raise ValueError("Last four digits must be exactly 4 numeric digits.")

    try:
        limit_float = float(credit_limit)
    except (ValueError, TypeError):
        raise ValueError("Credit limit must be a valid number.")

    if limit_float <= 0:
        raise ValueError("Credit limit must be strictly greater than 0.")

    try:
        closing_day_int = int(statement_closing_day)
        due_day_int = int(payment_due_day)
    except (ValueError, TypeError):
        raise ValueError("Statement closing day and payment due day must be valid integers.")

    if not (1 <= closing_day_int <= 31):
        raise ValueError("Statement closing day must be between 1 and 31.")
    if not (1 <= due_day_int <= 31):
        raise ValueError("Payment due day must be between 1 and 31.")

    try:
        fee_pct_float = max(0.0, float(cash_advance_fee_pct))
        min_fee_float = max(0.0, float(cash_advance_min_fee))
    except (ValueError, TypeError):
        fee_pct_float = 2.5
        min_fee_float = 250.0

    clean_color = (color or "#6366f1").strip()

    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO credit_cards (
            user_id, card_name, issuer, last_four, credit_limit,
            statement_closing_day, payment_due_day, cash_advance_fee_pct,
            cash_advance_min_fee, color
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            clean_name,
            clean_issuer,
            clean_four,
            round(limit_float, 2),
            closing_day_int,
            due_day_int,
            round(fee_pct_float, 2),
            round(min_fee_float, 2),
            clean_color,
        ),
    )
    card_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return get_credit_card_by_id(card_id, user_id, db_path=db_path)


def get_card_balances(
    card_id: int, credit_limit: float, db_path: Optional[str] = None
) -> Tuple[float, float, float]:
    """Calculates outstanding balance, remaining credit, and utilization percentage."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT 
            COALESCE(SUM(CASE WHEN type = 'EXPENSE' THEN amount ELSE 0 END), 0) AS total_expenses,
            COALESCE(SUM(CASE WHEN type = 'CREDIT' THEN amount ELSE 0 END), 0) AS total_credits
        FROM transactions
        WHERE card_id = ?;
        """,
        (card_id,),
    )
    row = cursor.fetchone()
    conn.close()
    total_expenses = float(row["total_expenses"])
    total_credits = float(row["total_credits"])
    outstanding = round(total_expenses - total_credits, 2)
    remaining = max(0.0, round(credit_limit - outstanding, 2))
    utilization = round((outstanding / credit_limit) * 100, 1) if credit_limit > 0 else 0.0
    return outstanding, remaining, utilization


def get_credit_card_by_id(
    card_id: int, user_id: int, db_path: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT 
            id, user_id, card_name, issuer, last_four, credit_limit,
            statement_closing_day, payment_due_day, cash_advance_fee_pct,
            cash_advance_min_fee, color, created_at
        FROM credit_cards
        WHERE id = ? AND user_id = ?
        """,
        (card_id, user_id),
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None

    card_dict = dict(row)
    credit_limit = float(card_dict["credit_limit"])
    outstanding, remaining, utilization = get_card_balances(card_id, credit_limit, db_path=db_path)

    card_dict["credit_limit"] = round(credit_limit, 2)
    card_dict["outstanding_balance"] = outstanding
    card_dict["remaining_credit"] = remaining
    card_dict["utilization_pct"] = utilization
    card_dict["cash_advance_fee_pct"] = float(card_dict["cash_advance_fee_pct"])
    card_dict["cash_advance_min_fee"] = float(card_dict["cash_advance_min_fee"])
    return card_dict


def get_user_credit_cards(
    user_id: int, db_path: Optional[str] = None
) -> List[Dict[str, Any]]:
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT 
            id, user_id, card_name, issuer, last_four, credit_limit,
            statement_closing_day, payment_due_day, cash_advance_fee_pct,
            cash_advance_min_fee, color, created_at
        FROM credit_cards
        WHERE user_id = ?
        ORDER BY id ASC
        """,
        (user_id,),
    )
    rows = cursor.fetchall()
    conn.close()

    cards = []
    for row in rows:
        c = dict(row)
        limit = float(c["credit_limit"])
        outstanding, remaining, utilization = get_card_balances(c["id"], limit, db_path=db_path)
        c["credit_limit"] = round(limit, 2)
        c["outstanding_balance"] = outstanding
        c["remaining_credit"] = remaining
        c["utilization_pct"] = utilization
        c["cash_advance_fee_pct"] = float(c["cash_advance_fee_pct"])
        c["cash_advance_min_fee"] = float(c["cash_advance_min_fee"])
        cards.append(c)

    return cards


def delete_credit_card(
    card_id: int, user_id: int, db_path: Optional[str] = None
) -> bool:
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM credit_cards WHERE id = ? AND user_id = ?",
        (card_id, user_id),
    )
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def get_statement_cycles(
    statement_closing_day: int,
    payment_due_day: int,
    num_cycles: int = 6,
    ref_date: Optional[date] = None,
) -> List[Dict[str, Any]]:
    today = ref_date or date.today()
    cycles = []

    # Determine current cycle closing anchor
    if today.day <= statement_closing_day:
        anchor_year = today.year
        anchor_month = today.month
    else:
        anchor_month = today.month + 1
        anchor_year = today.year
        if anchor_month > 12:
            anchor_month = 1
            anchor_year += 1

    for i in range(num_cycles):
        m = anchor_month - i
        y = anchor_year
        while m < 1:
            m += 12
            y -= 1

        max_days = calendar.monthrange(y, m)[1]
        closing_day = min(statement_closing_day, max_days)
        cycle_end = date(y, m, closing_day)

        prev_m = m - 1
        prev_y = y
        if prev_m < 1:
            prev_m = 12
            prev_y -= 1
        prev_max_days = calendar.monthrange(prev_y, prev_m)[1]
        prev_closing_day = min(statement_closing_day, prev_max_days)
        prev_closing_date = date(prev_y, prev_m, prev_closing_day)
        cycle_start = prev_closing_date + timedelta(days=1)

        if payment_due_day > statement_closing_day:
            due_y, due_m = y, m
        else:
            due_m = m + 1
            due_y = y
            if due_m > 12:
                due_m = 1
                due_y += 1
        due_max_days = calendar.monthrange(due_y, due_m)[1]
        actual_due_day = min(payment_due_day, due_max_days)
        due_date = date(due_y, due_m, actual_due_day)

        month_label = cycle_end.strftime("%b %Y")
        is_current = (i == 0)

        cycles.append({
            "cycle_name": f"{month_label} Statement" + (" (Current)" if is_current else ""),
            "start_date": cycle_start.strftime("%Y-%m-%d"),
            "end_date": cycle_end.strftime("%Y-%m-%d"),
            "due_date": due_date.strftime("%Y-%m-%d"),
            "is_current": is_current,
        })

    return cycles


def calculate_bill_analysis(
    card_id: int,
    user_id: int,
    num_cycles: int = 6,
    ref_date: Optional[date] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    card = get_credit_card_by_id(card_id, user_id, db_path=db_path)
    if not card:
        raise ValueError("Credit card not found.")

    cycles_meta = get_statement_cycles(
        statement_closing_day=card["statement_closing_day"],
        payment_due_day=card["payment_due_day"],
        num_cycles=num_cycles,
        ref_date=ref_date,
    )

    conn = get_db_connection(db_path)
    cursor = conn.cursor()

    cycles_analysis = []
    for c in cycles_meta:
        cursor.execute(
            """
            SELECT 
                COALESCE(SUM(CASE WHEN type = 'EXPENSE' THEN amount ELSE 0 END), 0) AS total_spent,
                COALESCE(SUM(CASE WHEN type = 'CREDIT' THEN amount ELSE 0 END), 0) AS payments_made,
                COUNT(id) AS transaction_count
            FROM transactions
            WHERE card_id = ? AND date >= ? AND date <= ?
            """,
            (card_id, c["start_date"], c["end_date"]),
        )
        row = cursor.fetchone()
        spent = round(float(row["total_spent"]), 2)
        payments = round(float(row["payments_made"]), 2)
        billed = round(spent - payments, 2)
        full_due = max(0.0, billed)

        if billed <= 0:
            min_due = 0.0
        elif billed < 500.0:
            min_due = billed
        else:
            min_due = round(max(500.0, billed * 0.05), 2)

        cycles_analysis.append({
            "cycle_name": c["cycle_name"],
            "start_date": c["start_date"],
            "end_date": c["end_date"],
            "due_date": c["due_date"],
            "is_current": c["is_current"],
            "total_spent": spent,
            "payments_made": payments,
            "total_billed": billed,
            "full_amount_due": full_due,
            "minimum_amount_due": min_due,
            "transaction_count": int(row["transaction_count"]),
        })

    # Spending breakdown by category for this card
    cursor.execute(
        """
        SELECT 
            c.id AS category_id,
            c.name AS category_name,
            c.color AS category_color,
            c.icon AS category_icon,
            SUM(t.amount) AS total_amount,
            COUNT(t.id) AS transaction_count
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE t.card_id = ? AND t.type = 'EXPENSE'
        GROUP BY c.id, c.name, c.color, c.icon
        ORDER BY total_amount DESC
        """,
        (card_id,),
    )
    cat_rows = cursor.fetchall()
    total_card_spent = sum(float(r["total_amount"]) for r in cat_rows)
    spending_by_category = [
        {
            "category_id": r["category_id"],
            "name": r["category_name"],
            "color": r["category_color"],
            "icon": r["category_icon"],
            "total": round(float(r["total_amount"]), 2),
            "percentage": round((float(r["total_amount"]) / total_card_spent * 100), 1)
            if total_card_spent > 0
            else 0.0,
            "count": int(r["transaction_count"]),
        }
        for r in cat_rows
    ]

    # Transaction list for this card
    cursor.execute(
        """
        SELECT 
            t.id, t.type, t.amount, t.description, t.date,
            t.is_cash_advance, t.cash_advance_fee, t.cash_advance_dest,
            c.name AS category_name, c.color AS category_color, c.icon AS category_icon
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE t.card_id = ?
        ORDER BY t.date DESC, t.id DESC
        LIMIT 100
        """,
        (card_id,),
    )
    tx_rows = cursor.fetchall()
    conn.close()

    transactions = [dict(r) for r in tx_rows]
    current_cycle = cycles_analysis[0] if cycles_analysis else None

    return {
        "card": card,
        "current_cycle": current_cycle,
        "statement_cycles": cycles_analysis,
        "spending_by_category": spending_by_category,
        "transactions": transactions,
    }


def create_cash_advance(
    user_id: int,
    card_id: int,
    amount: float,
    destination_account: str,
    fee_pct: Optional[float] = None,
    min_fee: Optional[float] = None,
    date_str: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    card = get_credit_card_by_id(card_id, user_id, db_path=db_path)
    if not card:
        raise ValueError("Credit card not found.")

    dest = (destination_account or "").strip()
    if not dest:
        raise ValueError("Destination account (e.g. 'Savings account') is required.")

    try:
        amt_float = float(amount)
    except (ValueError, TypeError):
        raise ValueError("Cash advance amount must be a valid number.")

    if amt_float <= 0:
        raise ValueError("Cash advance amount must be strictly greater than 0.")

    # Determine fee
    active_fee_pct = float(fee_pct if fee_pct is not None else card["cash_advance_fee_pct"])
    active_min_fee = float(min_fee if min_fee is not None else card["cash_advance_min_fee"])
    calc_fee = amt_float * (active_fee_pct / 100.0)
    fee = round(max(active_min_fee, calc_fee), 2)
    total_charged = round(amt_float + fee, 2)

    # Validate remaining limit
    if total_charged > card["remaining_credit"]:
        raise ValueError(
            f"Insufficient available credit. Card has ₹{card['remaining_credit']:.2f} remaining, but cash advance with fee requires ₹{total_charged:.2f}."
        )

    tx_date = validate_date(date_str) if date_str else date.today().strftime("%Y-%m-%d")

    # Fetch user categories for fee and withdrawal
    user_cats = get_user_categories(user_id, cat_type="EXPENSE", db_path=db_path)
    if not user_cats:
        raise ValueError("No expense categories found for user.")

    # Preferred fee category
    fee_cat = next(
        (c for c in user_cats if "fee" in c["name"].lower() or "charge" in c["name"].lower()),
        user_cats[0],
    )
    # Preferred transfer/withdrawal category
    misc_cat = next(
        (c for c in user_cats if "misc" in c["name"].lower()),
        user_cats[0],
    )

    withdrawal_comment = f"Cash advance – transfer from {card['issuer']} ending {card['last_four']} to {dest}"
    fee_comment = f"Cash advance fee – transfer from {card['issuer']} ending {card['last_four']} to {dest}"

    # 1. Record the withdrawal on the credit card
    tx_withdrawal = create_transaction(
        user_id=user_id,
        category_id=misc_cat["id"],
        t_type="EXPENSE",
        amount=amt_float,
        description=withdrawal_comment,
        date_str=tx_date,
        card_id=card_id,
        is_cash_advance=1,
        cash_advance_dest=dest,
        db_path=db_path,
    )

    # 2. Record the extra charge (fee) with specific required comment
    tx_fee = create_transaction(
        user_id=user_id,
        category_id=fee_cat["id"],
        t_type="EXPENSE",
        amount=fee,
        description=fee_comment,
        date_str=tx_date,
        card_id=card_id,
        is_cash_advance=1,
        cash_advance_fee=fee,
        cash_advance_dest=dest,
        db_path=db_path,
    )

    # Refetch updated card
    updated_card = get_credit_card_by_id(card_id, user_id, db_path=db_path)

    return {
        "message": "Cash advance processed successfully.",
        "withdrawal_amount": amt_float,
        "fee_amount": fee,
        "total_charged": total_charged,
        "fee_comment": fee_comment,
        "withdrawal_transaction": tx_withdrawal,
        "fee_transaction": tx_fee,
        "card": updated_card,
    }
