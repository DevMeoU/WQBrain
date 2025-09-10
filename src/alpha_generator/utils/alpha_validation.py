"""
Alpha Validation Module

This module provides functions for validating alpha quality using Information Coefficient (IC)
and related statistical measures.
"""

import numpy as np
import pandas as pd
from typing import Union, Dict, Any
import logging

logger = logging.getLogger(__name__)

def compute_ic(signal_df: pd.DataFrame, forward_returns_df: pd.DataFrame) -> pd.Series:
    """
    Compute Information Coefficient (IC) between signals and forward returns.
    
    Args:
        signal_df: DataFrame with signal values (dates as index, instruments as columns)
        forward_returns_df: DataFrame with forward returns (dates as index, instruments as columns)
        
    Returns:
        Series of IC values per date
    """
    # Align the dataframes by date
    common_dates = signal_df.index.intersection(forward_returns_df.index)
    if len(common_dates) == 0:
        logger.warning("No common dates between signal and forward returns data")
        return pd.Series(dtype=float)
    
    signal_aligned = signal_df.loc[common_dates]
    returns_aligned = forward_returns_df.loc[common_dates]
    
    # Compute IC for each date (cross-sectional correlation)
    ic_series = pd.Series(index=common_dates, dtype=float)
    
    for date in common_dates:
        signal_date = signal_aligned.loc[date]
        returns_date = returns_aligned.loc[date]
        
        # Remove NaN values
        valid_mask = ~(signal_date.isna() | returns_date.isna())
        if valid_mask.sum() < 2:
            ic_series[date] = np.nan
            continue
            
        signal_valid = signal_date[valid_mask]
        returns_valid = returns_date[valid_mask]
        
        # Compute Spearman correlation
        try:
            ic_value = signal_valid.corr(returns_valid, method='spearman')
            ic_series[date] = ic_value
        except Exception as e:
            logger.warning(f"Failed to compute IC for date {date}: {e}")
            ic_series[date] = np.nan
    
    return ic_series

def ic_summary(ic_series: pd.Series) -> Dict[str, Any]:
    """
    Compute summary statistics for IC series.
    
    Args:
        ic_series: Series of IC values per date
        
    Returns:
        Dictionary with IC summary statistics
    """
    if len(ic_series) == 0 or ic_series.isna().all():
        return {
            "mean": 0.0,
            "std": 0.0,
            "tstat": 0.0,
            "n": 0,
            "ic_ir": 0.0
        }
    
    # Remove NaN values
    valid_ic = ic_series.dropna()
    
    if len(valid_ic) == 0:
        return {
            "mean": 0.0,
            "std": 0.0,
            "tstat": 0.0,
            "n": 0,
            "ic_ir": 0.0
        }
    
    mean_ic = valid_ic.mean()
    std_ic = valid_ic.std()
    n = len(valid_ic)
    
    # Compute t-statistic
    if std_ic > 0 and n > 1:
        tstat = mean_ic / (std_ic / np.sqrt(n))
        ic_ir = mean_ic / std_ic if std_ic > 0 else 0.0
    else:
        tstat = 0.0
        ic_ir = 0.0
    
    return {
        "mean": float(mean_ic),
        "std": float(std_ic),
        "tstat": float(tstat),
        "n": int(n),
        "ic_ir": float(ic_ir)
    }

def bootstrap_ic_pvalue(ic_series: pd.Series, n_boot: int = 2000) -> float:
    """
    Compute bootstrap p-value for IC mean.
    
    Args:
        ic_series: Series of IC values per date
        n_boot: Number of bootstrap samples
        
    Returns:
        Bootstrap p-value (probability that IC mean is <= 0)
    """
    if len(ic_series) == 0 or ic_series.isna().all():
        return 1.0
    
    # Remove NaN values
    valid_ic = ic_series.dropna()
    
    if len(valid_ic) == 0:
        return 1.0
    
    # Compute observed mean
    observed_mean = valid_ic.mean()
    
    # Bootstrap sampling
    bootstrap_means = []
    n_valid = len(valid_ic)
    
    for _ in range(n_boot):
        # Sample with replacement
        bootstrap_sample = np.random.choice(valid_ic.values, size=n_valid, replace=True)
        bootstrap_mean = np.mean(bootstrap_sample)
        bootstrap_means.append(bootstrap_mean)
    
    # Compute p-value (proportion of bootstrap means <= 0)
    bootstrap_means = np.array(bootstrap_means)
    p_value = np.mean(bootstrap_means <= 0)
    
    return float(p_value)

def rolling_ic(ic_series: pd.Series, window: int = 63) -> pd.Series:
    """
    Compute rolling IC over a specified window.
    
    Args:
        ic_series: Series of IC values per date
        window: Rolling window size (default: 63 trading days ≈ 3 months)
        
    Returns:
        Series of rolling IC means
    """
    if len(ic_series) == 0:
        return pd.Series(dtype=float)
    
    # Compute rolling mean
    rolling_mean = ic_series.rolling(window=window, min_periods=1).mean()
    
    return rolling_mean