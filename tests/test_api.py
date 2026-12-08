import os
import tempfile
import pytest
from app import app
from database import init_db


@pytest.fixture
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    init_db(db_path=path)

    # Monkeypatch DEFAULT_DB_PATH for isolated testing
    import database
    orig_path = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = path

    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "test-secret-key"

    with app.test_client() as test_client:
        yield test_client

    database.DEFAULT_DB_PATH = orig_path
    try:
        os.remove(path)
    except OSError:
        pass


def test_full_api_workflow(client):
    # 1. Unauthenticated request to /api/summary should return 401
    resp = client.get("/api/summary")
    assert resp.status_code == 401

    # 2. Register user
    reg_resp = client.post(
        "/api/auth/register",
        json={
            "email": "sarah@tracker.com",
            "password": "mypassword123",
            "name": "Sarah Connor",
            "initial_balance": 500.0,
        },
    )
    assert reg_resp.status_code == 201
    user_data = reg_resp.get_json()["user"]
    assert user_data["name"] == "Sarah Connor"
    assert user_data["initial_balance"] == 500.0

    # 3. Check current user /api/auth/me
    me_resp = client.get("/api/auth/me")
    assert me_resp.status_code == 200
    assert me_resp.get_json()["user"]["email"] == "sarah@tracker.com"

    # 4. Fetch default categories
    cats_resp = client.get("/api/categories")
    assert cats_resp.status_code == 200
    categories = cats_resp.get_json()["categories"]
    assert len(categories) > 0

    expense_cat = next(c for c in categories if c["type"] == "EXPENSE")
    credit_cat = next(c for c in categories if c["type"] == "CREDIT")

    # 5. Add a Credit transaction (Salary: $3000)
    tx_cred = client.post(
        "/api/transactions",
        json={
            "type": "CREDIT",
            "category_id": credit_cat["id"],
            "amount": 3000.0,
            "description": "Tech Salary",
            "date": "2026-11-02",
        },
    )
    assert tx_cred.status_code == 201

    # 6. Add an Expense transaction (Groceries: $120.50)
    tx_exp = client.post(
        "/api/transactions",
        json={
            "type": "EXPENSE",
            "category_id": expense_cat["id"],
            "amount": 120.50,
            "description": "Weekly Supermarket",
            "date": "2026-11-03",
        },
    )
    assert tx_exp.status_code == 201
    exp_id = tx_exp.get_json()["transaction"]["id"]

    # 7. Fetch summary for 'all'
    sum_resp = client.get("/api/summary?period=all")
    assert sum_resp.status_code == 200
    summary = sum_resp.get_json()["summary"]

    # Initial balance was 500.0
    # Credits = 3000.0
    # Expenses = 120.50
    # Closing balance = 500 + 3000 - 120.50 = 3379.50
    assert summary["opening_balance"] == 500.0
    assert summary["total_credits"] == 3000.0
    assert summary["total_expenses"] == 120.50
    assert summary["closing_balance"] == 3379.50

    # 8. Filter transactions by type
    filter_exp = client.get("/api/transactions?type=EXPENSE")
    assert filter_exp.status_code == 200
    assert len(filter_exp.get_json()["transactions"]) == 1

    filter_cred = client.get("/api/transactions?type=CREDIT")
    assert filter_cred.status_code == 200
    assert len(filter_cred.get_json()["transactions"]) == 1

    # 9. Delete the expense transaction
    del_resp = client.delete(f"/api/transactions/{exp_id}")
    assert del_resp.status_code == 200

    # 10. Check summary again after deletion
    sum_after = client.get("/api/summary?period=all").get_json()["summary"]
    assert sum_after["total_expenses"] == 0.0
    assert sum_after["closing_balance"] == 3500.0

    # 11. Logout
    client.post("/api/auth/logout")
    logged_out_me = client.get("/api/auth/me").get_json()
    assert logged_out_me["user"] is None
