import pytest
from auth import authenticate_user, register_user, update_initial_balance, validate_email


def test_email_validation():
    assert validate_email("user@example.com") is True
    assert validate_email("first.last@domain.co.uk") is True
    assert validate_email("invalid-email") is False
    assert validate_email("") is False
    assert validate_email("user@") is False


def test_register_and_authenticate(temp_db):
    user = register_user(
        email="jane@example.com",
        password="password123",
        name="Jane Doe",
        initial_balance=500.0,
        db_path=temp_db,
    )
    assert user["id"] is not None
    assert user["email"] == "jane@example.com"
    assert user["name"] == "Jane Doe"
    assert user["initial_balance"] == 500.0

    # Successful authentication
    authenticated = authenticate_user("jane@example.com", "password123", db_path=temp_db)
    assert authenticated is not None
    assert authenticated["id"] == user["id"]

    # Wrong password
    wrong_pw = authenticate_user("jane@example.com", "wrongPass", db_path=temp_db)
    assert wrong_pw is None

    # Non-existent user
    non_existent = authenticate_user("unknown@example.com", "password123", db_path=temp_db)
    assert non_existent is None


def test_duplicate_email_rejected(temp_db, sample_user):
    with pytest.raises(ValueError, match="already exists"):
        register_user(
            email="test@example.com",
            password="anotherpassword",
            name="Imposter",
            db_path=temp_db,
        )


def test_weak_password_rejected(temp_db):
    with pytest.raises(ValueError, match="at least 6 characters"):
        register_user(
            email="weak@example.com",
            password="123",
            name="Weak User",
            db_path=temp_db,
        )


def test_update_initial_balance(temp_db, sample_user):
    updated = update_initial_balance(sample_user["id"], 2500.50, db_path=temp_db)
    assert updated["initial_balance"] == 2500.50
