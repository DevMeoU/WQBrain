"""
Standardized Path Setup Utility for Brainiac Project

This module provides a consistent way to set up Python paths across all modules,
eliminating the need for manual sys.path manipulation in individual files.

Usage:
    from src.utils.path_setup import setup_project_path
    setup_project_path()
"""

import sys
from pathlib import Path
from typing import Optional


def setup_project_path(levels_up: int = 3) -> Path:
    """
    Set up the project path for imports consistently across all modules.
    
    Args:
        levels_up: Number of directory levels to go up from current file
                  to reach project root (default: 3 for most src files)
    
    Returns:
        Path: Project root path
        
    Example:
        # For files in src/alpha_generator/engines/
        setup_project_path(3)  # Goes up 3 levels to project root
        
        # For files in tests/integration/
        setup_project_path(2)  # Goes up 2 levels to project root
    """
    # Get the caller's file path
    import inspect
    caller_frame = inspect.currentframe().f_back
    caller_file = Path(caller_frame.f_code.co_filename)
    
    # Calculate project root
    project_root = caller_file.parents[levels_up]
    src_dir = project_root / "src"
    
    # Add src directory to Python path if not already present
    src_str = str(src_dir)
    if src_str not in sys.path:
        sys.path.insert(0, src_str)
    
    return project_root


def setup_test_path() -> Path:
    """
    Set up path for test files.
    
    Returns:
        Path: Project root path
    """
    return setup_project_path(levels_up=2)


def get_project_root() -> Optional[Path]:
    """
    Get the project root directory by looking for key project files.
    
    Returns:
        Path: Project root if found, None otherwise
    """
    current = Path.cwd()
    
    # Look for key project files that indicate project root
    key_files = ['pyproject.toml', 'requirements.txt', 'run_brainiac.py']
    
    # Search up the directory tree
    for parent in [current] + list(current.parents):
        if any((parent / key_file).exists() for key_file in key_files):
            return parent
    
    return None


def ensure_src_in_path() -> None:
    """
    Ensure the src directory is in Python path, regardless of current location.
    This is a fallback method for cases where setup_project_path() can't be used.
    """
    project_root = get_project_root()
    if project_root:
        src_dir = project_root / "src"
        src_str = str(src_dir)
        if src_str not in sys.path:
            sys.path.insert(0, src_str)


# Convenience function for most common use case
def standard_setup() -> Path:
    """
    Standard setup for most src files (3 levels up from current file).
    
    Returns:
        Path: Project root path
    """
    return setup_project_path(3)