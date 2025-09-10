"""
Expression Utilities for Alpha Robustification

This module provides utilities for transforming and robustifying alpha expressions
to improve their performance and reduce turnover.
"""

import re
import logging
from typing import Dict, Any, Optional, List
import pandas as pd

logger = logging.getLogger(__name__)

def robustify_expression(expr: str, config: Optional[Dict[str, Any]] = None) -> str:
    """
    Robustify a FAST expression by applying various transformations to improve quality.
    
    Transformations applied:
    1. Scale by volatility (ts_stddev)
    2. Add smoothing (decay_linear or ts_mean)
    3. Industry neutralization if missing
    4. Signal thresholding
    5. Minimum smoothing for very short expressions
    
    Args:
        expr: The FAST expression to robustify
        config: Configuration dictionary with parameters:
            - vol_window: Window for volatility scaling (default: 7)
            - decay_k: Window for decay/mean smoothing (default: 5)
            - threshold: Percentile threshold for signal filtering (default: 0.7)
            
    Returns:
        Robustified expression string
    """
    if config is None:
        config = {}
    
    # Get configuration parameters with defaults
    vol_window = config.get('vol_window', 7)
    decay_k = config.get('decay_k', 5)
    threshold = config.get('threshold', 0.7)
    
    original_expr = expr
    transformed_expr = expr
    
    logger.debug(f"Starting robustification of expression: {expr}")
    
    # Check if expression is very short (e.g., only rank(...))
    if _is_very_short_expression(expr):
        logger.debug("Expression is very short, applying minimum smoothing and scale")
        transformed_expr = _apply_minimum_smoothing(transformed_expr, decay_k)
        transformed_expr = _apply_scale(transformed_expr, vol_window)
    
    # 1. Add volatility scaling if not already present
    if not _has_scale(transformed_expr):
        logger.debug(f"Adding scale with ts_stddev(window={vol_window})")
        transformed_expr = _apply_scale(transformed_expr, vol_window)
    
    # 2. Add smoothing if expression has delta/short windows and doesn't already have smoothing
    if _has_short_windows(transformed_expr) and not _has_smoothing(transformed_expr):
        logger.debug(f"Adding smoothing with decay_linear(window={decay_k})")
        transformed_expr = _apply_smoothing(transformed_expr, decay_k)
    
    # 3. Add industry neutralization if missing and expression is concentrated
    # But only if it's not already neutralized
    if _is_concentrated(transformed_expr) and not _has_indneutralize(transformed_expr):
        logger.debug("Adding industry neutralization")
        transformed_expr = _apply_indneutralize(transformed_expr)
    
    # 4. Add threshold wrapper for strong signals if not already thresholded
    if not _has_threshold(transformed_expr):
        logger.debug(f"Adding threshold filter (percentile={threshold})")
        transformed_expr = _apply_threshold(transformed_expr, threshold)
    
    # Log the transformation
    if original_expr != transformed_expr:
        logger.info(f"ROBUSTIFY: {original_expr[:50]}... -> {transformed_expr[:50]}...")
    
    return transformed_expr

def _is_very_short_expression(expr: str) -> bool:
    """Check if expression is very short (e.g., only rank(...))."""
    # Remove whitespace and check if it's a simple rank expression
    clean_expr = re.sub(r'\s+', '', expr)
    simple_rank_pattern = r'^rank\([^()]+\)$'
    return bool(re.match(simple_rank_pattern, clean_expr))

def _has_short_windows(expr: str) -> bool:
    """Check if expression has delta/short windows that need smoothing."""
    # Look for delta functions or short time windows
    delta_patterns = [r'delta\(', r'ts_delta\(', r'ts_returns\(']
    short_window_patterns = [r'\([^)]*[, ](?:1|2|3|4|5)[, )]']
    
    for pattern in delta_patterns:
        if re.search(pattern, expr):
            return True
    
    for pattern in short_window_patterns:
        if re.search(pattern, expr):
            return True
    
    return False

def _has_smoothing(expr: str) -> bool:
    """Check if expression already has smoothing operators."""
    smoothing_ops = [
        'decay_linear', 'ts_decay_linear', 'ts_mean', 'ts_rank', 
        'hump_decay', 'ts_decay_exp_window'
    ]
    
    for op in smoothing_ops:
        if op in expr:
            return True
    return False

def _has_scale(expr: str) -> bool:
    """Check if expression already has scaling."""
    # More precise check to avoid false positives
    scale_pattern = r'\bscale\s*\('
    return bool(re.search(scale_pattern, expr))

def _has_indneutralize(expr: str) -> bool:
    """Check if expression already has industry neutralization."""
    # More precise check to avoid false positives
    indneutralize_pattern = r'\b(indneutralize|group_neutralize)\s*\('
    return bool(re.search(indneutralize_pattern, expr))

def _has_threshold(expr: str) -> bool:
    """Check if expression already has thresholding."""
    # Look for case statements that might be thresholds
    threshold_patterns = [r'\bcase\s*\(', r'\btrade_when\s*\(']
    
    for pattern in threshold_patterns:
        if re.search(pattern, expr):
            return True
    return False

def _is_concentrated(expr: str) -> bool:
    """Check if expression is concentrated (has rank without neutralization)."""
    # Check if there are rank operations but no neutralization
    rank_pattern = r'\brank\s*\('
    has_rank = bool(re.search(rank_pattern, expr))
    has_neutralization = _has_indneutralize(expr)
    
    return has_rank and not has_neutralization

def _apply_smoothing(expr: str, decay_k: int) -> str:
    """Apply smoothing to expression."""
    # Prefer decay_linear for smoothing
    return f"decay_linear({expr}, {decay_k})"

def _apply_scale(expr: str, vol_window: int) -> str:
    """Apply volatility scaling to expression."""
    return f"scale({expr}, ts_stddev(close, {vol_window}))"

def _apply_indneutralize(expr: str) -> str:
    """Apply industry neutralization to expression."""
    return f"indneutralize({expr}, IndClass.industry)"

def _apply_threshold(expr: str, threshold: float) -> str:
    """Apply threshold filtering to expression."""
    # Fast expression version of threshold
    return f"case(>(abs({expr}), {threshold}), {expr}, 0)"

def _apply_minimum_smoothing(expr: str, decay_k: int) -> str:
    """Apply minimum smoothing for very short expressions."""
    # For very short expressions, apply both smoothing and scaling
    smoothed = f"ts_mean({expr}, {decay_k})"
    return smoothed