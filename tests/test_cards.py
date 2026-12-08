import pytest
from datetime import date
from database import init_db
from models import (
    create_credit_card,
    get_user_credit_cards,
    get_credit_card_by_id,
    delete_credit_card,
    get_card_balances,
    get_statement_cycles,
    calculate_bill_analysis,
    create_cash_advance,
    create_transaction,
    get_user_categories,
)


def test_card_input_validation(temp_db, sample_user):
    """Ensures input validation and error states for card fields."""
    user_id = sample_user["id"]

    # 1. Empty card name
    with pytest.raises(ValueError, match="Card name/label is required"):
        create_credit_card(user_id=user_id, card_name="", issuer="Visa", last_four="1234", credit_limit=50000, statement_closing_day=15, payment_due_day=5, db_path=temp_db)

    # 2. Empty issuer
    with pytest.raises(ValueError, match="Card issuer is required"):
        create_credit_card(user_id=user_id, card_name="Millennia", issuer="", last_four="1234", credit_limit=50000, statement_closing_day=15, payment_due_day=5, db_path=temp_db)

    # 3. Invalid last four digits (must be exactly 4 digits, never store full number)
    with pytest.raises(ValueError, match="Last four digits must be exactly 4 numeric digits"):
        create_credit_card(user_id=user_id, card_name="Millennia", issuer="Visa", last_four="12", credit_limit=50000, statement_closing_day=15, payment_due_day=5, db_path=temp_db)

    with pytest.raises(ValueError, match="Last four digits must be exactly 4 numeric digits"):
        create_credit_card(user_id=user_id, card_name="Millennia", issuer="Visa", last_four="12345", credit_limit=50000, statement_closing_day=15, payment_due_day=5, db_path=temp_db)

    with pytest.raises(ValueError, match="Last four digits must be exactly 4 numeric digits"):
        create_credit_card(user_id=user_id, card_name="Millennia", issuer="Visa", last_four="abcd", credit_limit=50000, statement_closing_day=15, payment_due_day=5, db_path=temp_db)

    # 4. Credit limit must be > 0
    with pytest.raises(ValueError, match="Credit limit must be strictly greater than 0"):
        create_credit_card(user_id=user_id, card_name="Millennia", issuer="Visa", last_four="1234", credit_limit=0, statement_closing_day=15, payment_due_day=5, db_path=temp_db)

    with pytest.raises(ValueError, match="Credit limit must be strictly greater than 0"):
        create_credit_card(user_id=user_id, card_name="Millennia", issuer="Visa", last_four="1234", credit_limit=-5000, statement_closing_day=15, payment_due_day=5, db_path=temp_db)

    # 5. Invalid statement closing day or due day (1-31)
    with pytest.raises(ValueError, match="Statement closing day must be between 1 and 31"):
        create_credit_card(user_id=user_id, card_name="Millennia", issuer="Visa", last_four="1234", credit_limit=50000, statement_closing_day=0, payment_due_day=5, db_path=temp_db)

    with pytest.raises(ValueError, match="Statement closing day must be between 1 and 31"):
        create_credit_card(user_id=user_id, card_name="Millennia", issuer="Visa", last_four="1234", credit_limit=50000, statement_closing_day=32, payment_due_day=5, db_path=temp_db)

    with pytest.raises(ValueError, match="Payment due day must be between 1 and 31"):
        create_credit_card(user_id=user_id, card_name="Millennia", issuer="Visa", last_four="1234", credit_limit=50000, statement_closing_day=15, payment_due_day=35, db_path=temp_db)


def test_remaining_credit_calculation(temp_db, sample_user):
    """
    Requirement 3: For each credit card, show the remaining available credit,
    calculated as credit limit minus outstanding balance, updating as transactions are recorded.
    """
    user_id = sample_user["id"]

    # Create credit card with ₹75,000 credit limit
    card = create_credit_card(
        user_id=user_id,
        card_name="HDFC Regalia",
        issuer="Visa",
        last_four="4321",
        credit_limit=75000.0,
        statement_closing_day=20,
        payment_due_day=10,
        db_path=temp_db,
    )
    assert card["remaining_credit"] == 75000.0
    assert card["outstanding_balance"] == 0.0
    assert card["utilization_pct"] == 0.0

    # Retrieve categories
    cats = get_user_categories(user_id, cat_type="EXPENSE", db_path=temp_db)
    grocery_cat = cats[0]

    income_cats = get_user_categories(user_id, cat_type="CREDIT", db_path=temp_db)
    credit_cat = income_cats[0]

    # 1. Record an expense on this card of ₹25,000
    create_transaction(
        user_id=user_id,
        category_id=grocery_cat["id"],
        t_type="EXPENSE",
        amount=25000.0,
        description="Laptop purchase",
        date_str=date.today().strftime("%Y-%m-%d"),
        card_id=card["id"],
        db_path=temp_db,
    )

    card_after_exp = get_credit_card_by_id(card["id"], user_id, db_path=temp_db)
    assert card_after_exp["outstanding_balance"] == 25000.0
    assert card_after_exp["remaining_credit"] == 50000.0  # 75,000 - 25,000
    assert card_after_exp["utilization_pct"] == 33.3

    # 2. Record a partial repayment (CREDIT on the card) of ₹10,000
    create_transaction(
        user_id=user_id,
        category_id=credit_cat["id"],
        t_type="CREDIT",
        amount=10000.0,
        description="Card bill payment",
        date_str=date.today().strftime("%Y-%m-%d"),
        card_id=card["id"],
        db_path=temp_db,
    )

    card_after_pay = get_credit_card_by_id(card["id"], user_id, db_path=temp_db)
    assert card_after_pay["outstanding_balance"] == 15000.0
    assert card_after_pay["remaining_credit"] == 60000.0  # 75,000 - 15,000
    assert card_after_pay["utilization_pct"] == 20.0


def test_bill_analysis_totals_and_cycles(temp_db, sample_user):
    """
    Requirement 4: Bill analysis covering current and past statement cycles:
    total billed, total spent, payments made, minimum and full amounts due, and due date.
    Spending breakdown per card by category and transaction list.
    """
    user_id = sample_user["id"]
    ref = date(2026, 11, 4)

    card = create_credit_card(
        user_id=user_id,
        card_name="ICICI Amazon Pay",
        issuer="ICICI",
        last_four="8899",
        credit_limit=100000.0,
        statement_closing_day=15,
        payment_due_day=5,
        db_path=temp_db,
    )

    cycles = get_statement_cycles(15, 5, num_cycles=4, ref_date=ref)
    assert len(cycles) == 4
    # Current cycle: start Oct 16, 2026 -> end Nov 15, 2026, due Dec 5, 2026
    current = cycles[0]
    assert current["start_date"] == "2026-10-16"
    assert current["end_date"] == "2026-11-15"
    assert current["due_date"] == "2026-12-05"
    assert current["is_current"] is True

    # Previous cycle: start Sep 16, 2026 -> end Oct 15, 2026, due Nov 5, 2026
    prev = cycles[1]
    assert prev["start_date"] == "2026-09-16"
    assert prev["end_date"] == "2026-10-15"
    assert prev["due_date"] == "2026-11-05"
    assert prev["is_current"] is False

    cats = get_user_categories(user_id, cat_type="EXPENSE", db_path=temp_db)
    c1, c2 = cats[0], cats[1]

    # Add transactions in previous cycle
    create_transaction(
        user_id=user_id,
        category_id=c1["id"],
        t_type="EXPENSE",
        amount=12000.0,
        description="Flight tickets",
        date_str="2026-10-02",
        card_id=card["id"],
        db_path=temp_db,
    )
    # Add transaction in current cycle
    create_transaction(
        user_id=user_id,
        category_id=c2["id"],
        t_type="EXPENSE",
        amount=8000.0,
        description="Dinner party",
        date_str="2026-10-25",
        card_id=card["id"],
        db_path=temp_db,
    )

    analysis = calculate_bill_analysis(card["id"], user_id, num_cycles=4, ref_date=ref, db_path=temp_db)
    stmt_cycles = analysis["statement_cycles"]

    # Current cycle check
    assert stmt_cycles[0]["total_spent"] == 8000.0
    assert stmt_cycles[0]["total_billed"] == 8000.0
    assert stmt_cycles[0]["full_amount_due"] == 8000.0
    assert stmt_cycles[0]["minimum_amount_due"] == 500.0  # max(500, 8000*0.05=400) -> 500
    assert stmt_cycles[0]["due_date"] == "2026-12-05"

    # Previous cycle check
    assert stmt_cycles[1]["total_spent"] == 12000.0
    assert stmt_cycles[1]["total_billed"] == 12000.0
    assert stmt_cycles[1]["full_amount_due"] == 12000.0
    assert stmt_cycles[1]["minimum_amount_due"] == 600.0  # max(500, 12000*0.05=600) -> 600
    assert stmt_cycles[1]["due_date"] == "2026-11-05"

    # Verify category breakdown & transaction list
    by_cat = analysis["spending_by_category"]
    assert len(by_cat) == 2
    assert len(analysis["transactions"]) == 2


def test_cash_advance_with_extra_charge_and_comment(temp_db, sample_user):
    """
    Requirement 5: Cash advance with extra charge:
    - Record withdrawal
    - Apply extra charge (configurable fee)
    - Show extra charge as expense in the expense list
    - Comment: "Cash advance fee – transfer from [Issuer] ending [last_four] to [destination account]"
    """
    user_id = sample_user["id"]

    card = create_credit_card(
        user_id=user_id,
        card_name="SBI SimplyCLICK",
        issuer="Visa",
        last_four="1234",
        credit_limit=60000.0,
        statement_closing_day=10,
        payment_due_day=30,
        cash_advance_fee_pct=3.0,
        cash_advance_min_fee=300.0,
        db_path=temp_db,
    )

    # Perform cash advance of ₹20,000 to "Savings account"
    res = create_cash_advance(
        user_id=user_id,
        card_id=card["id"],
        amount=20000.0,
        destination_account="Savings account",
        fee_pct=2.5,
        min_fee=250.0,
        db_path=temp_db,
    )

    # 20,000 * 2.5% = 500.0 (greater than min 250)
    assert res["withdrawal_amount"] == 20000.0
    assert res["fee_amount"] == 500.0
    assert res["total_charged"] == 20500.0

    # Verify exact required comment
    expected_comment = "Cash advance fee – transfer from Visa ending 1234 to Savings account"
    assert res["fee_comment"] == expected_comment
    assert res["fee_transaction"]["description"] == expected_comment
    assert res["fee_transaction"]["type"] == "EXPENSE"
    assert res["fee_transaction"]["amount"] == 500.0

    # Verify updated card balances
    card_updated = res["card"]
    assert card_updated["outstanding_balance"] == 20500.0
    assert card_updated["remaining_credit"] == 39500.0  # 60,000 - 20,500


def test_cash_advance_insufficient_credit(temp_db, sample_user):
    """Verifies cash advance is blocked when amount + fee exceeds available remaining credit."""
    user_id = sample_user["id"]

    card = create_credit_card(
        user_id=user_id,
        card_name="Axis Ace",
        issuer="Mastercard",
        last_four="9900",
        credit_limit=10000.0,
        statement_closing_day=15,
        payment_due_day=5,
        cash_advance_fee_pct=2.5,
        cash_advance_min_fee=250.0,
        db_path=temp_db,
    )

    # Trying to advance ₹10,000 + fee (₹250) = ₹10,250 which exceeds ₹10,000 limit
    with pytest.raises(ValueError, match="Insufficient available credit"):
        create_cash_advance(
            user_id=user_id,
            card_id=card["id"],
            amount=10000.0,
            destination_account="Bank Account",
            fee_pct=2.5,
            db_path=temp_db,
        )
