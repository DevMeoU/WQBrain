"""
Pytest configuration and shared fixtures for Brainiac test suite.
"""

import pytest
import tempfile
import shutil
import os
import json
from unittest.mock import Mock, AsyncMock
import asyncio

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    yield loop
    loop.close()

@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    temp_path = tempfile.mkdtemp()
    yield temp_path
    shutil.rmtree(temp_path)

@pytest.fixture
def mock_config():
    """Mock configuration for testing."""
    return {
        "api": {
            "groq": {
                "max_retries": 2,
                "initial_delay": 0.1,
                "models": {
                    "primary": "test-model",
                    "fallback": "test-fallback"
                }
            }
        },
        "cache": {
            "enabled": False,
            "directory": ".cache_test"
        },
        "processing": {
            "parallel": {
                "enabled": False,
                "max_workers": 1
            }
        },
        "logging": {
            "level": "DEBUG"
        }
    }

@pytest.fixture
def mock_api_keys():
    """Mock API keys for testing."""
    return {
        "GROQ_API_KEYS": "test_groq_key_1,test_groq_key_2",
        "DEEPINFRA_API_KEYS": "test_deepinfra_key_1",
        "OPENROUTER_API_KEYS": "test_openrouter_key_1"
    }

@pytest.fixture
def sample_alpha():
    """Sample alpha for testing."""
    return {
        "alpha_id": "test_alpha_001",
        "expression": "rank(close / delay(close, 20))",
        "universe": "TOP3000",
        "delay": 1,
        "decay": 10,
        "max_stock_weight": 0.01,
        "is_tradable": True
    }

@pytest.fixture
def mock_research_pdf_content():
    """Mock research PDF content."""
    return """
    Research Paper: Momentum Strategies in Equity Markets
    
    Abstract:
    This paper examines momentum strategies based on past returns.
    
    Strategy:
    Buy stocks with highest 20-day returns, short lowest returns.
    
    Results:
    The strategy shows significant alpha with Sharpe ratio of 1.2.
    """

@pytest.fixture
def mock_llm_response():
    """Mock LLM response for alpha generation."""
    return {
        "alphas": [
            {
                "expression": "rank(close / delay(close, 20))",
                "description": "20-day momentum strategy"
            }
        ]
    }

@pytest.fixture
def mock_simulation_response():
    """Mock simulation response."""
    return {
        "status": "completed",
        "alpha_id": "test_alpha_001",
        "sharpe": 1.2,
        "returns": 0.15,
        "turnover": 0.8
    }

@pytest.fixture
async def mock_http_session():
    """Mock HTTP session for API calls."""
    session = AsyncMock()
    response = AsyncMock()
    response.status = 200
    response.json = AsyncMock(return_value={"status": "success"})
    session.post = AsyncMock(return_value=response)
    session.get = AsyncMock(return_value=response)
    return session

@pytest.fixture
def test_database_path(temp_dir):
    """Path to test database."""
    return os.path.join(temp_dir, "test_alpha_results.db")

@pytest.fixture
def mock_wq_session():
    """Mock WorldQuant session."""
    session = Mock()
    session.simulate = Mock(return_value={"status": "success"})
    session.get_results = Mock(return_value={
        "sharpe": 1.2,
        "returns": 0.15,
        "drawdown": -0.05
    })
    return session