#!/usr/bin/env python3
"""
Demonstration script for the alpha robustification system.
"""

import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.utils.expression_utils import robustify_expression
from alpha_generator.utils.alpha_validation import compute_ic, ic_summary, bootstrap_ic_pvalue, rolling_ic
import pandas as pd
import numpy as np

def demonstrate_robustification():
    """Demonstrate the alpha robustification system."""
    print("=" * 80)
    print("BRAINIAC ALPHA ROBUSTIFICATION DEMONSTRATION")
    print("=" * 80)
    
    # Example 1: Simple rank expression
    print("\n1. Simple Rank Expression Robustification:")
    print("-" * 50)
    simple_expr = "rank(ts_mean(close,7)-ts_mean(close,14))"
    print(f"Original:  {simple_expr}")
    robustified = robustify_expression(simple_expr)
    print(f"Robustified: {robustified}")
    
    # Example 2: Expression with delta (should get smoothing)
    print("\n2. Delta Expression with Smoothing:")
    print("-" * 50)
    delta_expr = "rank(delta(close,1))"
    print(f"Original:  {delta_expr}")
    robustified = robustify_expression(delta_expr)
    print(f"Robustified: {robustified}")
    
    # Example 3: Custom configuration
    print("\n3. Custom Configuration Robustification:")
    print("-" * 50)
    expr = "rank(ts_delta(volume, 5))"
    config = {
        "vol_window": 14,
        "decay_k": 10,
        "threshold": 0.8
    }
    print(f"Original:  {expr}")
    print(f"Config:    {config}")
    robustified = robustify_expression(expr, config)
    print(f"Robustified: {robustified}")
    
    # Example 4: IC Validation
    print("\n4. Information Coefficient (IC) Validation:")
    print("-" * 50)
    # Create mock data
    np.random.seed(42)
    dates = pd.date_range('2020-01-01', periods=50)
    instruments = [f'STOCK_{i:02d}' for i in range(20)]
    
    # Generate signals with some correlation structure
    signals = pd.DataFrame(
        np.random.randn(50, 20),
        index=dates,
        columns=instruments
    )
    
    # Generate returns with some correlation to signals
    returns = pd.DataFrame(
        0.1 * signals + 0.05 * np.random.randn(50, 20),
        index=dates,
        columns=instruments
    )
    
    # Compute IC
    ic_series = compute_ic(signals, returns)
    summary = ic_summary(ic_series)
    p_value = bootstrap_ic_pvalue(ic_series, n_boot=100)
    rolling = rolling_ic(ic_series, window=10)
    
    print(f"IC Mean:     {summary['mean']:.4f}")
    print(f"IC Std:      {summary['std']:.4f}")
    print(f"IC t-stat:   {summary['tstat']:.4f}")
    print(f"IC IR:       {summary['ic_ir']:.4f}")
    print(f"Bootstrap p: {p_value:.4f}")
    print(f"Sample rolling IC: {rolling.tail(3).values}")
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    demonstrate_robustification()