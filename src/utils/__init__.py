"""
Utilities Module for Brainiac Project

This module contains utility functions and classes that are used
across the Brainiac project.

Components:
- path_setup: Standardized path configuration for imports

Features:
- Consistent project path setup
- Import path standardization
- Development utilities
"""

from .path_setup import setup_project_path, standard_setup, ensure_src_in_path

__version__ = "2.1.0"
__author__ = "Brainiac Development Team"

__all__ = [
    "setup_project_path",
    "standard_setup", 
    "ensure_src_in_path"
]