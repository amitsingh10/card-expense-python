import pytest
from models import (
    create_category,
    create_transaction,
    delete_transaction,
    get_transactions,
    get_user_categories,
)


def test_seed_categories_exist(temp_db, sample_user):
    categories = get_user_categories(sample_user["id"], db_path=temp_db)
    assert len(categories) > 0

    expense_cats = get_user_categories(sample_user["id"], cat_type="EXPENSE", db_path=temp_db)
    credit_cats = get_user_categories(sample_user["id"], cat_type="CREDIT", db_path=temp_db)

    assert len(expense_cats) >= 5
    assert len(credit_cats) >= 3


def test_create_and_fetch_transaction(temp_db, sample_user):
    user_id = sample_user["id"]
    expense_cats = get_user_categories(user_id, cat_type="EXPENSE", db_path=temp_db)
    cat = expense_cats[0]

    tx = create_transaction(
        user_id=user_id,
        category_id=cat["id"],
        t_type="EXPENSE",
        amount=45.50,
        description="Weekly Groceries",
        date_str="2026-11-04",
        db_path=temp_db,
    )

    assert tx["id"] is not None
    assert tx["amount"] == 45.50
    assert tx["type"] == "EXPENSE"
    assert tx["description"] == "Weekly Groceries"
    assert tx["date"] == "2026-11-04"

    # Fetch transactions
    transactions = get_transactions(user_id, db_path=temp_db)
    assert len(transactions) == 1
    assert transactions[0]["id"] == tx["id"]
    assert transactions[0]["category_name"] == cat["name"]


def test_transaction_validation_errors(temp_db, sample_user):
    user_id = sample_user["id"]
    expense_cats = get_user_categories(user_id, cat_type="EXPENSE", db_path=temp_db)
    credit_cats = get_user_categories(user_id, cat_type="CREDIT", db_path=temp_db)

    # 1. Negative or zero amount
    with pytest.raises(ValueError, match="greater than 0"):
        create_transaction(
            user_id=user_id,
            category_id=expense_cats[0]["id"],
            t_type="EXPENSE",
            amount=0,
            description="Free item",
            date_str="2026-11-04",
            db_path=temp_db,
        )

    # 2. Empty description
    with pytest.raises(ValueError, match="Description is required"):
        create_transaction(
            user_id=user_id,
            category_id=expense_cats[0]["id"],
            t_type="EXPENSE",
            amount=20.0,
            description="",
            date_str="2026-11-04",
            db_path=temp_db,
        )

    # 3. Invalid date format
    with pytest.raises(ValueError, match="Invalid date format"):
        create_transaction(
            user_id=user_id,
            category_id=expense_cats[0]["id"],
            t_type="EXPENSE",
            amount=20.0,
            description="Test",
            date_str="04-11-2026",
            db_path=temp_db,
        )

    # 4. Mismatched category type (EXPENSE category for CREDIT transaction)
    with pytest.raises(ValueError, match="does not match"):
        create_transaction(
            user_id=user_id,
            category_id=expense_cats[0]["id"],
            t_type="CREDIT",
            amount=100.0,
            description="Income",
            date_str="2026-11-04",
            db_path=temp_db,
        )


def test_filter_transactions(temp_db, sample_user):
    user_id = sample_user["id"]
    expense_cats = get_user_categories(user_id, cat_type="EXPENSE", db_path=temp_db)
    credit_cats = get_user_categories(user_id, cat_type="CREDIT", db_path=temp_db)

    create_transaction(
        user_id=user_id,
        category_id=expense_cats[0]["id"],
        t_type="EXPENSE",
        amount=50.0,
        description="Groceries shopping",
        date_str="2026-11-01",
        db_path=temp_db,
    )
    create_transaction(
        user_id=user_id,
        category_id=credit_cats[0]["id"],
        t_type="CREDIT",
        amount=2000.0,
        description="Monthly Salary",
        date_str="2026-11-02",
        db_path=temp_db,
    )

    # Filter by type EXPENSE
    expenses = get_transactions(user_id, filter_type="EXPENSE", db_path=temp_db)
    assert len(expenses) == 1
    assert expenses[0]["type"] == "EXPENSE"

    # Filter by type CREDIT
    credits = get_transactions(user_id, filter_type="CREDIT", db_path=temp_db)
    assert len(credits) == 1
    assert credits[0]["type"] == "CREDIT"

    # Search filter
    search_results = get_transactions(user_id, search="Salary", db_path=temp_db)
    assert len(search_results) == 1
    assert search_results[0]["description"] == "Monthly Salary"


def test_delete_transaction(temp_db, sample_user):
    user_id = sample_user["id"]
    expense_cats = get_user_categories(user_id, cat_type="EXPENSE", db_path=temp_db)

    tx = create_transaction(
        user_id=user_id,
        category_id=expense_cats[0]["id"],
        t_type="EXPENSE",
        amount=15.0,
        description="Coffee",
        date_str="2026-11-04",
        db_path=temp_db,
    )

    # Deleting transaction
    deleted = delete_transaction(tx["id"], user_id, db_path=temp_db)
    assert deleted is True

    # Confirm it is no longer listed
    remaining = get_transactions(user_id, db_path=temp_db)
    assert len(remaining) == 0
