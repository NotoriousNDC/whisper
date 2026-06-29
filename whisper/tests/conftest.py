"""Pytest configuration for Whisper tests"""

import pytest
import sys
from pathlib import Path

# Add whisper to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def pytest_configure(config):
    """Configure pytest"""
    config.addinivalue_line(
        "markers", "asyncio: mark test as async"
    )
