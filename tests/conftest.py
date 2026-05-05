"""Pytest configuration and fixtures."""

import tempfile
from pathlib import Path

import pytest


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def temp_csv_path(temp_dir):
    """Create a temporary CSV path."""
    return str(temp_dir / "test_songs.csv")


@pytest.fixture
def temp_downloads_dir(temp_dir):
    """Create a temporary downloads directory."""
    return str(temp_dir / "downloads")
