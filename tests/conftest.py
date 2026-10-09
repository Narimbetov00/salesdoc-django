"""Pytest Configuration and Fixtures for SalesDoc SDK."""
import pytest
from salesdoc.auth import MemoryTokenStorage
from salesdoc.client import SalesDocClient


@pytest.fixture
def memory_storage():
    return MemoryTokenStorage()


@pytest.fixture
def dummy_client(memory_storage):
    return SalesDocClient(
        base_url="https://test.salesdoc.io",
        login="test_user",
        password="test_password",
        token_storage=memory_storage,
        rate_limit_enabled=False,
        dry_run=False,
    )
