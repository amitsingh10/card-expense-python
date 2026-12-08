"""
Seeds demo user and realistic sample transactions for instant exploration.
"""
from datetime import date, timedelta
from auth import register_user
from database import init_db
from models import create_transaction, get_user_categories

DEMO_EMAIL = "demo@expensetracker.com"
DEMO_PASS = "password123"
DEMO_NAME = "Demo Explorer"

ADMIN_EMAIL = "admin@expensetracker.com"
ADMIN_PASS = "admin123456"
ADMIN_NAME = "System Admin"


def seed_demo_data(db_path=None):
    init_db(db_path=db_path)
    today = date.today()

    # 1. Seed Admin User
    try:
        admin_user = register_user(
            email=ADMIN_EMAIL,
            password=ADMIN_PASS,
            name=ADMIN_NAME,
            initial_balance=100000.00,
            is_admin=True,
            db_path=db_path,
        )
        print(f"Created admin user: {ADMIN_EMAIL} (password: {ADMIN_PASS})")
    except ValueError:
        from database import get_db_connection
        conn = get_db_connection(db_path)
        conn.execute("UPDATE users SET is_admin = 1 WHERE email = ?", (ADMIN_EMAIL,))
        conn.commit()
        conn.close()
        print(f"Admin user already exists: {ADMIN_EMAIL}")

    # 2. Seed Standard Demo User
    try:
        user = register_user(
            email=DEMO_EMAIL,
            password=DEMO_PASS,
            name=DEMO_NAME,
            initial_balance=25000.00,
            is_admin=False,
            db_path=db_path,
        )
        print(f"Created demo user: {DEMO_EMAIL} (password: {DEMO_PASS})")
    except ValueError:
        from auth import authenticate_user
        user = authenticate_user(DEMO_EMAIL, DEMO_PASS, db_path=db_path)
        print(f"Demo user already exists: {DEMO_EMAIL}")

    user_id = user["id"]
    # Clean previous demo transactions to refresh with INR amounts
    from database import get_db_connection
    conn = get_db_connection(db_path)
    conn.execute("DELETE FROM transactions WHERE user_id = ?", (user_id,))
    conn.execute("UPDATE users SET initial_balance = 25000.00 WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

    categories = get_user_categories(user_id, db_path=db_path)
    cat_by_name = {c["name"]: c for c in categories}

    # Sample transactions in INR
    sample_records = [
        # Credits
        ("Salary", "CREDIT", 75000.00, "Primary Tech Salary", (today.replace(day=1)).strftime("%Y-%m-%d")),
        ("Freelance & Business", "CREDIT", 18500.00, "Design consulting project", (today - timedelta(days=2)).strftime("%Y-%m-%d")),
        # Expenses
        ("Housing & Rent", "EXPENSE", 22000.00, "Monthly Apartment Rent", (today.replace(day=2)).strftime("%Y-%m-%d")),
        ("Utilities", "EXPENSE", 3250.00, "Electricity & High-speed Fiber", (today.replace(day=3)).strftime("%Y-%m-%d")),
        ("Groceries", "EXPENSE", 5420.00, "Organic Supermarket haul", (today - timedelta(days=5)).strftime("%Y-%m-%d")),
        ("Food & Dining", "EXPENSE", 2150.00, "Dinner with colleagues", (today - timedelta(days=3)).strftime("%Y-%m-%d")),
        ("Transportation", "EXPENSE", 1200.00, "Metro smart card recharge", (today - timedelta(days=4)).strftime("%Y-%m-%d")),
        ("Entertainment", "EXPENSE", 999.00, "Streaming & Gaming subscriptions", (today - timedelta(days=6)).strftime("%Y-%m-%d")),
        ("Health & Medical", "EXPENSE", 1500.00, "Prescriptions & Health checkup", (today - timedelta(days=1)).strftime("%Y-%m-%d")),
    ]

    for cat_name, t_type, amount, desc, tx_date in sample_records:
        cat = cat_by_name.get(cat_name)
        if cat:
            try:
                create_transaction(
                    user_id=user_id,
                    category_id=cat["id"],
                    t_type=t_type,
                    amount=amount,
                    description=desc,
                    date_str=tx_date,
                    db_path=db_path,
                )
            except Exception as e:
                pass

    print(f"Seeded {len(sample_records)} demo transactions successfully.")


if __name__ == "__main__":
    seed_demo_data()
