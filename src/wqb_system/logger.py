#!/usr/bin/env python3
"""
Logger configuration for WorldQuant BRAIN Alpha Generation System within Brainiac.

This module provides enhanced logging setup integrated with the Brainiac project structure.
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Dict, Any

try:
    import colorlog
    COLORLOG_AVAILABLE = True
except ImportError:
    COLORLOG_AVAILABLE = False


def setup_wqb_logging(config: Dict[str, Any]) -> logging.Logger:
    """Set up logging for the WQB system within Brainiac."""
    
    # Get configuration values
    log_level = config.get('level', 'INFO').upper()
    log_file = config.get('file', 'wqb_system.log')
    max_size_mb = config.get('max_size_mb', 10)
    backup_count = config.get('backup_count', 5)
    
    # Ensure log file path is absolute and within Brainiac's logs directory
    if isinstance(log_file, str):
        if not Path(log_file).is_absolute():
            project_root = Path(__file__).parent.parent.parent.parent
            log_dir = project_root / "logs" / "application"
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = log_dir / log_file
    
    # Create logger
    logger = logging.getLogger('wqb_system')
    logger.setLevel(getattr(logging, log_level))
    
    # Clear existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create formatters
    file_formatter = logging.Formatter(
        '%(asctime)s | %(name)s | %(levelname)s | %(filename)s:%(lineno)d | %(message)s'
    )
    
    if COLORLOG_AVAILABLE:
        console_formatter = colorlog.ColoredFormatter(
            '%(log_color)s%(asctime)s | %(name)s | %(levelname)s%(reset)s | %(message)s',
            datefmt='%H:%M:%S',
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'red,bg_white',
            }
        )
    else:
        console_formatter = logging.Formatter(
            '%(asctime)s | %(name)s | %(levelname)s | %(message)s',
            datefmt='%H:%M:%S'
        )
    
    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=max_size_mb * 1024 * 1024,
        backupCount=backup_count
    )
    file_handler.setLevel(getattr(logging, log_level))
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level))
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # Prevent propagation to avoid duplicate logs
    logger.propagate = False
    
    logger.info(f"WQB System logging initialized - Level: {log_level}, File: {log_file}")
    
    return logger


def get_wqb_logger(name: str = 'wqb_system') -> logging.Logger:
    """Get a logger instance for WQB system components."""
    return logging.getLogger(name)


# Alias for backward compatibility
setup_logging = setup_wqb_logging