"""
Test Suite for Brainiac

Comprehensive test suite covering unit tests, integration tests, and end-to-end testing.
"""

import pytest
import asyncio
import os
import sys

# Add src to path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Test configuration
pytest_plugins = ['pytest_asyncio']

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def test_config():
    """Test configuration fixture."""
    return {
        "api": {
            "test_mode": True,
            "timeout": 30
        },
        "cache": {
            "enabled": False
        },
        "logging": {
            "level": "DEBUG"
        }
    }