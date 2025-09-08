"""Basic tests for configuration defaults"""
import os
from src.core.config import Settings


def test_settings_defaults():
    s = Settings()
    assert isinstance(s.sqlite_db_path, str)
    assert isinstance(s.vector_dimension, int)
    assert s.vector_dimension > 0
    # Ensure directories method runs without error
    s._ensure_directories()
