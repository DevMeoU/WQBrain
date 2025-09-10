"""
WorldQuant BRAIN System Module

This module provides enhanced integration with WorldQuant BRAIN platform
for alpha generation, validation, and backtesting.

Components:
- config: Configuration management for WQB system
- logger: Logging setup for WQB operations
- integration: Core WQB integration functionality
- main: Standalone WQB system entry point

Features:
- Dynamic operator whitelist fetching
- Enhanced alpha validation
- BRAIN platform connectivity
- Comprehensive error handling
"""

from .config import WQBConfig
from .logger import setup_wqb_logging, get_wqb_logger
from .integration import BrainiacWQBIntegration

__version__ = "1.0.0"
__author__ = "Brainiac Development Team"

__all__ = [
    "WQBConfig",
    "setup_wqb_logging", 
    "get_wqb_logger",
    "BrainiacWQBIntegration"
]