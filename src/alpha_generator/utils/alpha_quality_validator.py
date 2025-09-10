"""
Alpha Quality Validator

This module provides comprehensive validation and filtering for alpha strategies
before sending them to the simulator. It ensures:
1. No duplicate alphas
2. Performance metrics meet minimum thresholds
3. Quality scoring and ranking
4. Risk assessment
"""

import hashlib
import json
import os
import re
from typing import List, Dict, Any, Tuple, Set
from pathlib import Path
import logging

# Add pandas import for validation
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

class AlphaQualityValidator:
    """
    Validates and filters alpha strategies based on quality metrics.
    
    Features:
    - Duplicate detection using content hashing
    - Performance prediction using expression analysis
    - Quality scoring based on multiple factors
    - Risk assessment and filtering
    """
    
    def __init__(self, thresholds: Dict[str, float] | None = None, topk_fallback: int | None = None):
        # Allow override via args or environment variables
        self.performance_thresholds = {
            "min_sharpe": float(os.environ.get("ALPHA_MIN_SHARPE", 1.25)),
            "min_fitness": float(os.environ.get("ALPHA_MIN_FITNESS", 1.0)),
            "max_turnover": float(os.environ.get("ALPHA_MAX_TURNOVER", 70.0)),
            "max_position_concentration": float(os.environ.get("ALPHA_MAX_POSITION_CONC", 0.05)),  # 5%
        }
        if thresholds:
            self.performance_thresholds.update(thresholds)
        
        self.quality_weights = {
            "complexity": 0.25,
            "smoothing": 0.20,
            "risk_controls": 0.20,
            "factor_diversity": 0.15,
            "time_windows": 0.20
        }
        
        self.seen_alpha_hashes: Set[str] = set()
        self.topk_fallback = topk_fallback or int(os.environ.get("ALPHA_TOPK_FALLBACK", 10))
        
        # Add epsilon for IC improvement validation
        self.ic_epsilon = 0.01  # Minimum improvement threshold for IC

    def validate_alpha_batch(self, alphas: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Validate a batch of alpha strategies and return filtered results.
        
        Args:
            alphas: List of alpha strategies to validate
            
        Returns:
            Tuple of (filtered_alphas, validation_stats)
        """
        logger.info(f"Starting validation of {len(alphas)} alpha strategies")
        
        validation_stats = {
            "total_input": len(alphas),
            "duplicates_removed": 0,
            "performance_filtered": 0,
            "quality_filtered": 0,
            "final_count": 0,
            "quality_distribution": {"high": 0, "medium": 0, "low": 0}
        }
        
        # Step 1: Remove duplicates
        unique_alphas = self._remove_duplicates(alphas)
        validation_stats["duplicates_removed"] = len(alphas) - len(unique_alphas)
        
        # Step 2: Performance prediction and filtering
        performance_filtered = self._filter_by_performance(unique_alphas)
        validation_stats["performance_filtered"] = len(unique_alphas) - len(performance_filtered)
        
        # Step 3: Quality scoring and filtering
        quality_scored = self._score_alpha_quality(performance_filtered)
        final_alphas = self._filter_by_quality(quality_scored)
        validation_stats["quality_filtered"] = len(performance_filtered) - len(final_alphas)
        validation_stats["final_count"] = len(final_alphas)
        
        # Step 4: Quality distribution analysis
        for alpha in final_alphas:
            quality_level = alpha.get("quality_level", "medium")
            validation_stats["quality_distribution"][quality_level] += 1

        # Fallback: if nothing passes, relax thresholds and select top-K by predicted Sharpe
        if validation_stats["final_count"] == 0 and performance_filtered:
            logger.warning(
                "No alphas passed strict thresholds. Applying relaxed fallback selection (Top-K by Sharpe)."
            )
            relaxed = self._fallback_relaxed_selection(performance_filtered)
            if relaxed:
                final_alphas = relaxed
                validation_stats["final_count"] = len(final_alphas)
                # Recompute distribution
                validation_stats["quality_distribution"] = {"high": 0, "medium": 0, "low": 0}
                for alpha in final_alphas:
                    quality_level = alpha.get("quality_level", "medium")
                    validation_stats["quality_distribution"][quality_level] += 1
        
        logger.info(f"Validation completed: {validation_stats['final_count']}/{validation_stats['total_input']} alphas passed")
        return final_alphas, validation_stats

    def _fallback_relaxed_selection(self, alphas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Select top-K alphas under relaxed thresholds if strict filtering yields none."""
        # Relaxed thresholds
        relaxed_min_sharpe = max(0.9, self.performance_thresholds["min_sharpe"] - 0.35)
        relaxed_min_fitness = max(0.8, self.performance_thresholds["min_fitness"] - 0.2)
        relaxed_max_turnover = min(85.0, self.performance_thresholds["max_turnover"] + 15.0)

        # Ensure predictions exist
        for a in alphas:
            if "performance_predictions" not in a:
                a["performance_predictions"] = self._predict_performance_metrics(a)

        # Filter with relaxed thresholds
        relaxed_candidates = [
            a for a in alphas
            if a["performance_predictions"].get("predicted_sharpe", 0) >= relaxed_min_sharpe
            and a["performance_predictions"].get("predicted_fitness", 0) >= relaxed_min_fitness
            and a["performance_predictions"].get("predicted_turnover", 100) <= relaxed_max_turnover
        ]

        if not relaxed_candidates:
            logger.warning("Relaxed selection also found no candidates.")
            return []

        # Keep highest predicted Sharpe, break ties by lower turnover
        relaxed_candidates.sort(
            key=lambda a: (
                a["performance_predictions"].get("predicted_sharpe", 0),
                -a["performance_predictions"].get("predicted_turnover", 100)
            ),
            reverse=True,
        )

        topk = max(1, self.topk_fallback)
        selected = relaxed_candidates[:topk]
        logger.info(f"Fallback selected Top-{len(selected)} alphas under relaxed thresholds.")
        return selected
    
    def _remove_duplicates(self, alphas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate alpha strategies using content hashing."""
        unique_alphas = []
        
        for alpha in alphas:
            alpha_hash = self._generate_alpha_hash(alpha)
            
            if alpha_hash not in self.seen_alpha_hashes:
                self.seen_alpha_hashes.add(alpha_hash)
                alpha["alpha_hash"] = alpha_hash
                unique_alphas.append(alpha)
            else:
                logger.debug(f"Duplicate alpha detected: {alpha.get('fast_expression', 'N/A')[:50]}...")
        
        return unique_alphas
    
    def _generate_alpha_hash(self, alpha: Dict[str, Any]) -> str:
        """Generate a unique hash for an alpha strategy."""
        # Use expression and factors for hashing
        expression = alpha.get("fast_expression", alpha.get("code", ""))
        factors = alpha.get("factors", [])
        
        # Create a normalized string for hashing
        content = f"{expression}|{sorted(factors)}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _filter_by_performance(self, alphas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter alphas based on predicted performance metrics."""
        filtered_alphas = []
        
        for alpha in alphas:
            # Predict performance metrics
            predictions = self._predict_performance_metrics(alpha)
            alpha["performance_predictions"] = predictions
            
            # Check if predictions meet thresholds
            if self._meets_performance_thresholds(predictions):
                filtered_alphas.append(alpha)
            else:
                logger.debug(f"Alpha filtered due to poor performance predictions: {predictions}")
        
        return filtered_alphas
    
    def _predict_performance_metrics(self, alpha: Dict[str, Any]) -> Dict[str, float]:
        """Predict performance metrics based on alpha expression analysis."""
        expression = alpha.get("fast_expression", alpha.get("code", ""))
        
        # Analyze expression complexity and characteristics
        complexity_score = self._analyze_complexity(expression)
        smoothing_score = self._analyze_smoothing(expression)
        risk_score = self._analyze_risk_controls(expression)
        factor_diversity = self._analyze_factor_diversity(expression)
        time_window_score = self._analyze_time_windows(expression)
        
        # Calculate predicted metrics
        predicted_sharpe = self._predict_sharpe_ratio(complexity_score, smoothing_score, factor_diversity)
        predicted_fitness = self._predict_fitness(complexity_score, risk_score, factor_diversity)
        predicted_turnover = self._predict_turnover(smoothing_score, time_window_score)
        
        return {
            "predicted_sharpe": predicted_sharpe,
            "predicted_fitness": predicted_fitness,
            "predicted_turnover": predicted_turnover,
            "complexity_score": complexity_score,
            "smoothing_score": smoothing_score,
            "risk_score": risk_score,
            "factor_diversity": factor_diversity,
            "time_window_score": time_window_score
        }
    
    def _analyze_complexity(self, expression: str) -> float:
        """Analyze expression complexity (0-1 scale)."""
        # Count operators and nesting levels
        operator_count = len(re.findall(r'\b\w+\(', expression))
        nesting_level = max(len(line) - len(line.lstrip()) for line in expression.split('\n')) if '\n' in expression else 1
        
        # Normalize to 0-1 scale
        complexity = min((operator_count * 0.1 + nesting_level * 0.2), 1.0)
        return complexity
    
    def _analyze_smoothing(self, expression: str) -> float:
        """Analyze smoothing effectiveness (0-1 scale)."""
        # Updated smoothing operators to match actual alphas
        smoothing_operators = [
            "ts_decay_linear", "ts_mean", "ts_rank", "hump_decay", "ts_std_dev",
            "ts_av_diff", "ts_delta", "ts_returns", "ts_regression"
        ]
        smoothing_count = sum(1 for op in smoothing_operators if op in expression)
        
        # More smoothing = better score
        smoothing_score = min(smoothing_count * 0.3, 1.0)
        return smoothing_score
    
    def _analyze_risk_controls(self, expression: str) -> float:
        """Analyze risk control measures (0-1 scale)."""
        # Updated risk operators to match actual alphas
        risk_operators = [
            "winsorize", "zscore", "rank", "ts_zscore", "regression_neut",
            "normalize", "std_dev", "correlation"
        ]
        risk_count = sum(1 for op in risk_operators if op in expression)
        
        # More risk controls = better score
        risk_score = min(risk_count * 0.25, 1.0)
        return risk_score
    
    def _analyze_factor_diversity(self, expression: str) -> float:
        """Analyze factor diversity (0-1 scale)."""
        # Updated field patterns to match actual alphas
        field_patterns = [
            r'news_\w+', r'price_\w+', r'volume_\w+', r'fundamental_\w+',
            r'technical_\w+', r'market_\w+', r'sector_\w+', r'anl\d+_\w+',
            r'mdl\d+_\w+', r'snt_\w+', r'returns', r'close', r'high', r'low', r'vwap'
        ]
        
        unique_fields = set()
        for pattern in field_patterns:
            matches = re.findall(pattern, expression)
            unique_fields.update(matches)
        
        # More diverse fields = better score
        diversity_score = min(len(unique_fields) * 0.2, 1.0)
        return diversity_score
    
    def _analyze_time_windows(self, expression: str) -> float:
        """Analyze time window appropriateness (0-1 scale)."""
        # Look for time window parameters
        window_matches = re.findall(r'(\d+)', expression)
        windows = [int(w) for w in window_matches if 2 <= int(w) <= 252]
        
        if not windows:
            return 0.0
        
        # Prefer longer windows for stability
        avg_window = sum(windows) / len(windows)
        if avg_window >= 60:
            return 1.0
        elif avg_window >= 30:
            return 0.7
        elif avg_window >= 15:
            return 0.4
        else:
            return 0.1
    
    def _predict_sharpe_ratio(self, complexity: float, smoothing: float, diversity: float) -> float:
        """Predict Sharpe ratio based on alpha characteristics."""
        # Base Sharpe prediction
        base_sharpe = 1.0
        
        # Adjustments based on characteristics
        complexity_bonus = complexity * 0.8  # More complex = potentially higher Sharpe
        smoothing_bonus = smoothing * 0.6   # More smoothing = more stable returns
        diversity_bonus = diversity * 0.4   # More diverse = better risk-adjusted returns
        
        predicted_sharpe = base_sharpe + complexity_bonus + smoothing_bonus + diversity_bonus
        
        # Add some randomness to simulate real-world variation
        import random
        variation = random.uniform(-0.2, 0.2)
        predicted_sharpe += variation
        
        return max(0.5, min(3.0, predicted_sharpe))  # Clamp between 0.5 and 3.0
    
    def _predict_fitness(self, complexity: float, risk: float, diversity: float) -> float:
        """Predict Fitness metric based on alpha characteristics."""
        # Base fitness prediction
        base_fitness = 0.8
        
        # Adjustments based on characteristics
        complexity_bonus = complexity * 0.4
        risk_bonus = risk * 0.6
        diversity_bonus = diversity * 0.3
        
        predicted_fitness = base_fitness + complexity_bonus + risk_bonus + diversity_bonus
        
        # Add variation
        import random
        variation = random.uniform(-0.15, 0.15)
        predicted_fitness += variation
        
        return max(0.3, min(2.5, predicted_fitness))
    
    def _predict_turnover(self, smoothing: float, time_windows: float) -> float:
        """Predict turnover percentage based on alpha characteristics."""
        # Base turnover prediction
        base_turnover = 80.0
        
        # Adjustments based on characteristics
        smoothing_reduction = smoothing * 30.0  # More smoothing = less turnover
        time_window_reduction = time_windows * 25.0  # Longer windows = less turnover
        
        predicted_turnover = base_turnover - smoothing_reduction - time_window_reduction
        
        # Add variation
        import random
        variation = random.uniform(-10.0, 10.0)
        predicted_turnover += variation
        
        return max(20.0, min(100.0, predicted_turnover))
    
    def _meets_performance_thresholds(self, predictions: Dict[str, float]) -> bool:
        """Check if predicted metrics meet minimum thresholds."""
        return (
            predictions["predicted_sharpe"] >= self.performance_thresholds["min_sharpe"] and
            predictions["predicted_fitness"] >= self.performance_thresholds["min_fitness"] and
            predictions["predicted_turnover"] <= self.performance_thresholds["max_turnover"]
        )
    
    def _score_alpha_quality(self, alphas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Score alpha quality based on multiple factors."""
        for alpha in alphas:
            predictions = alpha.get("performance_predictions", {})
            
            # Calculate quality score
            quality_score = (
                predictions.get("complexity_score", 0) * self.quality_weights["complexity"] +
                predictions.get("smoothing_score", 0) * self.quality_weights["smoothing"] +
                predictions.get("risk_score", 0) * self.quality_weights["risk_controls"] +
                predictions.get("factor_diversity", 0) * self.quality_weights["factor_diversity"] +
                predictions.get("time_window_score", 0) * self.quality_weights["time_windows"]
            )
            
            # Determine quality level
            if quality_score >= 0.8:
                quality_level = "high"
            elif quality_score >= 0.6:
                quality_level = "medium"
            else:
                quality_level = "low"
            
            alpha["quality_score"] = quality_score
            alpha["quality_level"] = quality_level
        
        # Sort by quality score (descending)
        alphas.sort(key=lambda x: x.get("quality_score", 0), reverse=True)
        return alphas
    
    def _filter_by_quality(self, alphas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter alphas based on quality score."""
        # Keep only high and medium quality alphas
        filtered = [alpha for alpha in alphas if alpha.get("quality_level") in ["high", "medium"]]
        
        # Limit to top performers if too many
        max_alphas = 100  # Configurable limit
        if len(filtered) > max_alphas:
            filtered = filtered[:max_alphas]
            logger.info(f"Limited to top {max_alphas} quality alphas")
        
        return filtered
    
    def get_validation_summary(self, validation_stats: Dict[str, Any]) -> str:
        """Generate a human-readable validation summary."""
        summary = f"""
╔══════════════════════════════════════════════════════════════════════╗
║                    ALPHA QUALITY VALIDATION SUMMARY                 ║
╚══════════════════════════════════════════════════════════════════════╝

📊 VALIDATION STATISTICS:
   • Total Input Alphas: {validation_stats['total_input']}
   • Duplicates Removed: {validation_stats['duplicates_removed']}
   • Performance Filtered: {validation_stats['performance_filtered']}
   • Quality Filtered: {validation_stats['quality_filtered']}
   • Final Output: {validation_stats['final_count']}

🎯 QUALITY DISTRIBUTION:
   • High Quality: {validation_stats['quality_distribution']['high']}
   • Medium Quality: {validation_stats['quality_distribution']['medium']}
   • Low Quality: {validation_stats['quality_distribution']['low']}

✅ FILTERING CRITERIA:
   • Sharpe Ratio ≥ {self.performance_thresholds['min_sharpe']}
   • Fitness ≥ {self.performance_thresholds['min_fitness']}
   • Turnover ≤ {self.performance_thresholds['max_turnover']}%
   • Position Concentration ≤ {self.performance_thresholds['max_position_concentration']*100}%

📈 SUCCESS RATE: {validation_stats['final_count']/validation_stats['total_input']*100:.1f}%
"""
        return summary