import os
import tempfile
import pytest

from database import init_db, seed_default_categories
from auth import register_user


@pytest.fixture
def temp_db():
    """Creates a temporary SQLite database file for isolation across tests."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    init_db(db_path=path)
    yield path
    try:
        os.remove(path)
    except OSError:
        pass


@pytest.fixture
def sample_user(temp_db):
    """Registers a sample user in the isolated database."""
    user = register_user(
        email="test@example.com",
        password="securePassword123",
        name="Alex Mercer",
        initial_balance=1000.0,
        db_path=temp_db,
    )
    return user
