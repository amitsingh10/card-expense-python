from datetime import date
import pytest
from models import (
    calculate_date_range,
    create_transaction,
    get_financial_summary,
    get_user_categories,
)


def test_date_range_calculations():
    # Test on a known Wednesday: 2026-11-04
    ref_date = date(2026, 11, 4)

    # Week should run from Monday 2026-11-02 to Sunday 2026-11-08
    week_start, week_end = calculate_date_range("week", ref_date=ref_date)
    assert week_start == "2026-11-02"
    assert week_end == "2026-11-08"

    # Month should run from 2026-11-01 to 2026-11-30
    month_start, month_end = calculate_date_range("month", ref_date=ref_date)
    assert month_start == "2026-11-01"
    assert month_end == "2026-11-30"

    # Last month should run from 2026-10-01 to 2026-10-31
    prev_start, prev_end = calculate_date_range("last_month", ref_date=ref_date)
    assert prev_start == "2026-10-01"
    assert prev_end == "2026-10-31"


def test_opening_and_closing_balance_with_prior_transactions(temp_db, sample_user):
    user_id = sample_user["id"]
    # sample_user starts with initial_balance = 1000.0
    expense_cats = get_user_categories(user_id, cat_type="EXPENSE", db_path=temp_db)
    credit_cats = get_user_categories(user_id, cat_type="CREDIT", db_path=temp_db)

    # 1. Transactions in October (prior to November)
    create_transaction(
        user_id=user_id,
        category_id=credit_cats[0]["id"],
        t_type="CREDIT",
        amount=500.0,
        description="October Bonus",
        date_str="2026-10-15",
        db_path=temp_db,
    )
    create_transaction(
        user_id=user_id,
        category_id=expense_cats[0]["id"],
        t_type="EXPENSE",
        amount=200.0,
        description="October Groceries",
        date_str="2026-10-20",
        db_path=temp_db,
    )

    # 2. Transactions in November
    create_transaction(
        user_id=user_id,
        category_id=credit_cats[0]["id"],
        t_type="CREDIT",
        amount=3000.0,
        description="November Salary",
        date_str="2026-11-01",
        db_path=temp_db,
    )
    create_transaction(
        user_id=user_id,
        category_id=expense_cats[0]["id"],
        t_type="EXPENSE",
        amount=400.0,
        description="November Rent",
        date_str="2026-11-02",
        db_path=temp_db,
    )
    create_transaction(
        user_id=user_id,
        category_id=expense_cats[1]["id"],
        t_type="EXPENSE",
        amount=150.0,
        description="November Dining Out",
        date_str="2026-11-03",
        db_path=temp_db,
    )

    # Compute summary for November (Custom range: 2026-11-01 to 2026-11-30)
    summary_nov = get_financial_summary(
        user_id=user_id,
        period="custom",
        custom_start="2026-11-01",
        custom_end="2026-11-30",
        db_path=temp_db,
    )

    # Prior balance before Nov 1:
    # initial (1000) + prior credits (500) - prior expenses (200) = 1300.0
    assert summary_nov["opening_balance"] == 1300.0

    # November totals:
    # Total credits = 3000.0
    assert summary_nov["total_credits"] == 3000.0
    # Total expenses = 400.0 + 150.0 = 550.0
    assert summary_nov["total_expenses"] == 550.0

    # Closing balance:
    # opening (1300.0) + credits (3000.0) - expenses (550.0) = 3750.0
    assert summary_nov["closing_balance"] == 3750.0
    assert summary_nov["net_change"] == 2450.0
    assert summary_nov["count_credits"] == 1
    assert summary_nov["count_expenses"] == 2

    # Category breakdown verification
    breakdown = summary_nov["category_breakdown"]
    assert len(breakdown) == 2
    # Rent (400) should be first
    assert breakdown[0]["total"] == 400.0
    assert breakdown[1]["total"] == 150.0


def test_all_time_balance_summary(temp_db, sample_user):
    user_id = sample_user["id"]
    expense_cats = get_user_categories(user_id, cat_type="EXPENSE", db_path=temp_db)
    credit_cats = get_user_categories(user_id, cat_type="CREDIT", db_path=temp_db)

    create_transaction(
        user_id=user_id,
        category_id=credit_cats[0]["id"],
        t_type="CREDIT",
        amount=100.0,
        description="Refund",
        date_str="2026-11-01",
        db_path=temp_db,
    )
    create_transaction(
        user_id=user_id,
        category_id=expense_cats[0]["id"],
        t_type="EXPENSE",
        amount=40.0,
        description="Book",
        date_str="2026-11-02",
        db_path=temp_db,
    )

    summary_all = get_financial_summary(user_id=user_id, period="all", db_path=temp_db)
    assert summary_all["opening_balance"] == 1000.0  # Initial baseline
    assert summary_all["total_credits"] == 100.0
    assert summary_all["total_expenses"] == 40.0
    assert summary_all["closing_balance"] == 1060.0
