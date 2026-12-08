import pytest
from app import app
from database import get_app_settings, update_app_settings
from auth import register_user


@pytest.fixture
def client(temp_db):
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "test-secret"
    from database import DEFAULT_DB_PATH
    import database
    orig_db = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = temp_db

    with app.test_client() as c:
        yield c

    database.DEFAULT_DB_PATH = orig_db


def test_theme_settings_persistent_db(temp_db):
    """Verifies that app settings are persistently stored and updated in SQLite database."""
    initial = get_app_settings(temp_db)
    assert initial["admin_theme_color"] == "#6366f1"
    assert initial["admin_font_color"] == "#f9fafb"

    # Update settings
    updated = update_app_settings(
        {
            "admin_theme_color": "#059669",
            "admin_font_color": "#111827",
            "admin_theme_mode": "light",
            "cash_advance_fee_pct": "3.5",
        },
        db_path=temp_db,
    )
    assert updated["admin_theme_color"] == "#059669"
    assert updated["admin_font_color"] == "#111827"
    assert updated["admin_theme_mode"] == "light"
    assert updated["cash_advance_fee_pct"] == "3.5"

    # Re-fetch from fresh query to verify persistence
    reloaded = get_app_settings(temp_db)
    assert reloaded["admin_theme_color"] == "#059669"
    assert reloaded["admin_font_color"] == "#111827"
    assert reloaded["admin_theme_mode"] == "light"


def test_admin_theme_api_endpoints(client, temp_db):
    """Verifies public GET and authenticated Admin PATCH endpoints for theme configuration."""
    # 1. Public GET returns default settings
    res = client.get("/api/settings/theme")
    assert res.status_code == 200
    data = res.get_json()
    assert "settings" in data
    assert data["settings"]["admin_theme_color"] == "#6366f1"

    # 2. Register regular user & log in
    reg_user = register_user("user@example.com", "pass123456", "User Regular", 0.0, db_path=temp_db)
    client.post("/api/auth/login", json={"email": "user@example.com", "password": "pass123456"})

    # Regular user attempting admin theme update should receive 403 Forbidden
    res_forbidden = client.patch(
        "/api/admin/settings/theme",
        json={"admin_theme_color": "#dc2626"},
    )
    assert res_forbidden.status_code == 403

    # 3. Register admin user & log in
    admin_user = register_user("admin@example.com", "adminSecret123", "Site Admin", 0.0, is_admin=True, db_path=temp_db)
    client.post("/api/auth/login", json={"email": "admin@example.com", "password": "adminSecret123"})

    # Admin updates theme palette app-wide
    res_admin = client.patch(
        "/api/admin/settings/theme",
        json={
            "admin_theme_color": "#9333ea",
            "admin_font_color": "#faf5ff",
            "admin_theme_mode": "dark",
            "cash_advance_fee_pct": 2.8,
            "cash_advance_min_fee": 300.0,
        },
    )
    assert res_admin.status_code == 200
    data_admin = res_admin.get_json()
    assert data_admin["settings"]["admin_theme_color"] == "#9333ea"
    assert data_admin["settings"]["admin_font_color"] == "#faf5ff"

    # 4. Verify public endpoint now serves updated theme palette to every user
    client.post("/api/auth/logout")
    res_public_after = client.get("/api/settings/theme")
    assert res_public_after.status_code == 200
    data_after = res_public_after.get_json()
    assert data_after["settings"]["admin_theme_color"] == "#9333ea"
    assert data_after["settings"]["admin_font_color"] == "#faf5ff"
