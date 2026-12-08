import os
import secrets
from flask import Flask, g, jsonify, render_template, request, session

from auth import (
    admin_required,
    authenticate_user,
    get_user_by_id,
    login_required,
    register_user,
    update_initial_balance,
)
from database import get_app_settings, init_db, update_app_settings
from models import (
    calculate_bill_analysis,
    create_cash_advance,
    create_category,
    create_credit_card,
    create_transaction,
    delete_credit_card,
    delete_transaction,
    delete_user_by_admin,
    get_admin_system_metrics,
    get_all_users_for_admin,
    get_financial_summary,
    get_transactions,
    get_user_categories,
    get_user_credit_cards,
    toggle_user_admin_role,
)

app = Flask(__name__)
# Secret key for session signing
app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Ensure tables are initialized on startup
init_db()


# --------------------------------------------------------------------------
# Page Routes
# --------------------------------------------------------------------------
@app.route("/")
def index():
    settings = get_app_settings()
    return render_template("index.html", settings=settings)


# --------------------------------------------------------------------------
# Auth API Endpoints
# --------------------------------------------------------------------------
@app.route("/api/auth/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    email = data.get("email", "")
    password = data.get("password", "")
    name = data.get("name", "")
    initial_balance = data.get("initial_balance", 0.0)

    try:
        user = register_user(
            email=email,
            password=password,
            name=name,
            initial_balance=initial_balance,
        )
        session["user_id"] = user["id"]
        return jsonify({"message": "Registration successful", "user": user}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Registration failed. Please try again."}), 500


@app.route("/api/auth/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    email = data.get("email", "")
    password = data.get("password", "")

    user = authenticate_user(email=email, password=password)
    if not user:
        return jsonify({"error": "Invalid email or password."}), 401

    session["user_id"] = user["id"]
    return jsonify({"message": "Login successful", "user": user})


@app.route("/api/auth/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"})


@app.route("/api/auth/me", methods=["GET"])
def api_me():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"user": None})
    user = get_user_by_id(user_id)
    if not user:
        session.clear()
        return jsonify({"user": None})
    return jsonify({"user": user})


@app.route("/api/auth/initial-balance", methods=["PATCH"])
@login_required
def api_update_initial_balance():
    data = request.get_json(silent=True) or {}
    new_balance = data.get("initial_balance")
    try:
        user = update_initial_balance(g.user_id, new_balance)
        return jsonify({"message": "Initial balance updated", "user": user})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


# --------------------------------------------------------------------------
# Category API Endpoints
# --------------------------------------------------------------------------
@app.route("/api/categories", methods=["GET"])
@login_required
def api_get_categories():
    cat_type = request.args.get("type")
    categories = get_user_categories(g.user_id, cat_type=cat_type)
    return jsonify({"categories": categories})


@app.route("/api/categories", methods=["POST"])
@login_required
def api_create_category():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "")
    cat_type = data.get("type", "EXPENSE")
    color = data.get("color", "#64748b")
    icon = data.get("icon", "tag")

    try:
        category = create_category(
            user_id=g.user_id,
            name=name,
            cat_type=cat_type,
            color=color,
            icon=icon,
        )
        return jsonify({"message": "Category created", "category": category}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


# --------------------------------------------------------------------------
# Theme & App Settings Endpoints
# --------------------------------------------------------------------------
@app.route("/api/settings/theme", methods=["GET"])
def api_get_theme_settings():
    settings = get_app_settings()
    return jsonify({"settings": settings})


@app.route("/api/admin/settings/theme", methods=["PATCH"])
@admin_required
def api_admin_update_theme():
    data = request.get_json(silent=True) or {}
    allowed = [
        "admin_theme_color",
        "admin_font_color",
        "admin_theme_mode",
        "cash_advance_fee_pct",
        "cash_advance_min_fee",
    ]
    to_update = {k: v for k, v in data.items() if k in allowed and v is not None}
    updated = update_app_settings(to_update)
    return jsonify({"message": "Theme settings updated successfully.", "settings": updated})


# --------------------------------------------------------------------------
# Credit Card API Endpoints
# --------------------------------------------------------------------------
@app.route("/api/cards", methods=["GET"])
@login_required
def api_get_cards():
    cards = get_user_credit_cards(g.user_id)
    return jsonify({"cards": cards})


@app.route("/api/cards", methods=["POST"])
@login_required
def api_create_card():
    data = request.get_json(silent=True) or {}
    try:
        card = create_credit_card(
            user_id=g.user_id,
            card_name=data.get("card_name", ""),
            issuer=data.get("issuer", ""),
            last_four=data.get("last_four", ""),
            credit_limit=data.get("credit_limit", 0),
            statement_closing_day=data.get("statement_closing_day", 1),
            payment_due_day=data.get("payment_due_day", 1),
            cash_advance_fee_pct=data.get("cash_advance_fee_pct", 2.5),
            cash_advance_min_fee=data.get("cash_advance_min_fee", 250.0),
            color=data.get("color", "#6366f1"),
        )
        return jsonify({"message": "Credit card added successfully.", "card": card}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/cards/<int:card_id>", methods=["GET"])
@login_required
def api_get_card_analysis(card_id):
    try:
        analysis = calculate_bill_analysis(card_id=card_id, user_id=g.user_id)
        return jsonify({"analysis": analysis})
    except ValueError as e:
        return jsonify({"error": str(e)}), 404


@app.route("/api/cards/<int:card_id>", methods=["DELETE"])
@login_required
def api_delete_card(card_id):
    deleted = delete_credit_card(card_id=card_id, user_id=g.user_id)
    if not deleted:
        return jsonify({"error": "Credit card not found or unauthorized."}), 404
    return jsonify({"message": "Credit card deleted successfully."})


@app.route("/api/cards/<int:card_id>/cash-advance", methods=["POST"])
@login_required
def api_cash_advance(card_id):
    data = request.get_json(silent=True) or {}
    amount = data.get("amount")
    dest = data.get("destination_account")
    fee_pct = data.get("fee_pct")
    min_fee = data.get("min_fee")
    date_str = data.get("date")

    try:
        res = create_cash_advance(
            user_id=g.user_id,
            card_id=card_id,
            amount=amount,
            destination_account=dest,
            fee_pct=fee_pct,
            min_fee=min_fee,
            date_str=date_str,
        )
        return jsonify(res), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


# --------------------------------------------------------------------------
# Transaction API Endpoints
# --------------------------------------------------------------------------
@app.route("/api/transactions", methods=["GET"])
@login_required
def api_get_transactions():
    filter_type = request.args.get("type")
    category_id = request.args.get("category_id", type=int)
    card_id = request.args.get("card_id", type=int)
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    search = request.args.get("search")

    try:
        transactions = get_transactions(
            user_id=g.user_id,
            filter_type=filter_type,
            category_id=category_id,
            card_id=card_id,
            start_date=start_date,
            end_date=end_date,
            search=search,
        )
        return jsonify({"transactions": transactions})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/transactions", methods=["POST"])
@login_required
def api_create_transaction():
    data = request.get_json(silent=True) or {}
    t_type = data.get("type", "EXPENSE")
    amount = data.get("amount")
    category_id = data.get("category_id")
    card_id = data.get("card_id")
    description = data.get("description", "")
    date_str = data.get("date", "")

    try:
        tx = create_transaction(
            user_id=g.user_id,
            category_id=int(category_id),
            t_type=t_type,
            amount=amount,
            description=description,
            date_str=date_str,
            card_id=int(card_id) if card_id else None,
        )
        return jsonify({"message": "Transaction recorded", "transaction": tx}), 201
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/transactions/<int:transaction_id>", methods=["DELETE"])
@login_required
def api_delete_transaction(transaction_id):
    deleted = delete_transaction(transaction_id=transaction_id, user_id=g.user_id)
    if not deleted:
        return jsonify({"error": "Transaction not found or unauthorized."}), 404
    return jsonify({"message": "Transaction deleted successfully"})


# --------------------------------------------------------------------------
# Financial Summary / Dashboard API
# --------------------------------------------------------------------------
@app.route("/api/summary", methods=["GET"])
@login_required
def api_get_summary():
    period = request.args.get("period", "month")
    custom_start = request.args.get("start_date")
    custom_end = request.args.get("end_date")

    try:
        summary = get_financial_summary(
            user_id=g.user_id,
            period=period,
            custom_start=custom_start,
            custom_end=custom_end,
        )
        return jsonify({"summary": summary})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


# --------------------------------------------------------------------------
# Admin Panel API Endpoints (RBAC Protected)
# --------------------------------------------------------------------------
@app.route("/api/admin/metrics", methods=["GET"])
@admin_required
def api_admin_metrics():
    metrics = get_admin_system_metrics()
    return jsonify({"metrics": metrics})


@app.route("/api/admin/users", methods=["GET"])
@admin_required
def api_admin_users():
    users = get_all_users_for_admin()
    return jsonify({"users": users})


@app.route("/api/admin/users/<int:target_user_id>", methods=["DELETE"])
@admin_required
def api_admin_delete_user(target_user_id):
    try:
        deleted = delete_user_by_admin(target_user_id=target_user_id, admin_user_id=g.user_id)
        if not deleted:
            return jsonify({"error": "User not found."}), 404
        return jsonify({"message": "User deleted successfully."})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/admin/users/<int:target_user_id>/role", methods=["PATCH"])
@admin_required
def api_admin_toggle_role(target_user_id):
    try:
        res = toggle_user_admin_role(target_user_id=target_user_id, admin_user_id=g.user_id)
        return jsonify({"message": "User role updated successfully.", "result": res})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"[+] Expense Tracker running at: http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=False)
