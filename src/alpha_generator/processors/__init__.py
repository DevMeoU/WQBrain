"""
Alpha Generation Processors Module

This module contains processors for converting various input formats
into standardized alpha expressions.

Components:
- research_paper_processor: PDF research paper analysis and alpha extraction
- text_strategy_processor: Text strategy conversion to alpha expressions

Features:
- Multi-format input processing
- Research paper analysis
- Strategy text parsing
- Alpha expression generation
- Validation and formatting
"""

from .research_paper_processor import research_main
from .text_strategy_processor import strategies_main

__version__ = "2.1.0"
__author__ = "Brainiac Development Team"

__all__ = [
    "research_main",
    "strategies_main"
]