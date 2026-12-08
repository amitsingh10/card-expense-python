import os
import tempfile
import pytest
from app import app
from auth import register_user
from database import init_db


@pytest.fixture
def admin_client():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    init_db(db_path=path)

    import database
    orig_path = database.DEFAULT_DB_PATH
    database.DEFAULT_DB_PATH = path

    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "admin-secret-test"

    # Register admin and standard users
    admin = register_user("admin@test.com", "adminpass123", "Admin User", 10000.0, is_admin=True, db_path=path)
    regular = register_user("regular@test.com", "userpass123", "Regular User", 1000.0, is_admin=False, db_path=path)

    with app.test_client() as test_client:
        yield test_client, admin, regular

    database.DEFAULT_DB_PATH = orig_path
    try:
        os.remove(path)
    except OSError:
        pass


def test_admin_access_control(admin_client):
    client, admin, regular = admin_client

    # 1. Unauthenticated gets 401
    resp = client.get("/api/admin/metrics")
    assert resp.status_code == 401

    # 2. Regular user gets 403 Forbidden
    client.post("/api/auth/login", json={"email": "regular@test.com", "password": "userpass123"})
    resp_reg = client.get("/api/admin/metrics")
    assert resp_reg.status_code == 403

    # 3. Admin user gets 200 OK
    client.post("/api/auth/logout")
    client.post("/api/auth/login", json={"email": "admin@test.com", "password": "adminpass123"})

    resp_admin = client.get("/api/admin/metrics")
    assert resp_admin.status_code == 200
    metrics = resp_admin.get_json()["metrics"]
    assert metrics["total_users"] == 2

    # 4. Fetch users list
    resp_users = client.get("/api/admin/users")
    assert resp_users.status_code == 200
    users = resp_users.get_json()["users"]
    assert len(users) == 2

    # 5. Admin promotes regular user
    promote_resp = client.patch(f"/api/admin/users/{regular['id']}/role")
    assert promote_resp.status_code == 200
    assert promote_resp.get_json()["result"]["is_admin"] is True

    # 6. Admin cannot demote themselves
    self_demote = client.patch(f"/api/admin/users/{admin['id']}/role")
    assert self_demote.status_code == 400

    # 7. Admin cannot delete themselves
    self_delete = client.delete(f"/api/admin/users/{admin['id']}")
    assert self_delete.status_code == 400

    # 8. Admin deletes regular user
    del_resp = client.delete(f"/api/admin/users/{regular['id']}")
    assert del_resp.status_code == 200

    # Verify count decremented
    resp_users_after = client.get("/api/admin/users")
    assert len(resp_users_after.get_json()["users"]) == 1
