"""
AlphaGen Engine - Enhanced Alpha Generation and Analysis

This module implements the AlphaGen approach for generating and analyzing alpha expressions
with detailed performance evaluation and improvement suggestions.
"""

import json
import random
import re
from typing import List, Dict, Any, Tuple
from pathlib import Path
import pandas as pd
import numpy as np

from alpha_generator.utils.logger import get_logger
from alpha_generator.utils.alpha_validation import compute_ic, ic_summary, bootstrap_ic_pvalue, rolling_ic

logger = get_logger(__name__)

class AlphaGenEngine:
    """
    Enhanced Alpha Generation Engine based on AlphaGen principles.
    
    Features:
    - Advanced alpha expression generation
    - Detailed performance analysis
    - Iterative improvement suggestions
    - New feature proposals for pipeline enhancement
    """
    
    def __init__(self):
        # Define common data fields and operators
        self.common_fields = [
            "close", "open", "high", "low", "volume", "vwap", "returns",
            "market_cap", "pe_ratio", "eps", "beta", "dividend_yield"
        ]
        
        self.common_operators = [
            "rank", "ts_rank", "ts_mean", "ts_delta", "ts_std_dev", "ts_zscore",
            "correlation", "covariance", "decay_linear", "ts_decay_linear",
            "scale", "zscore", "indneutralize", "ts_regression"
        ]
        
        self.performance_metrics = [
            "Sharpe", "Fitness", "Turnover", "Alpha Quality Factor", 
            "Turnover Stability", "Sub‑Universe Robustness"
        ]
        self.yearly_stats = ["2020", "2021", "2022", "2023", "2024"]
        
    def generate_alpha_expression(self, data_fields: List[str] = None, operators: List[str] = None) -> str:
        """
        Generate a valid BRAIN syntax alpha expression using provided data fields and operators.
        
        Args:
            data_fields: List of available data fields (uses common fields if not provided)
            operators: List of allowed operators (uses common operators if not provided)
            
        Returns:
            Valid alpha expression string
        """
        if data_fields is None:
            data_fields = self.common_fields
            
        if operators is None:
            operators = self.common_operators
        
        # Select a random field and operator
        field = random.choice(data_fields)
        operator = random.choice(operators)
        region = "USA"  # Default region
        
        return self._generate_valid_expression(field, operator, region)
    
    def _generate_valid_expression(self, field: str, operator: str, region: str) -> str:
        """
        Generate a valid alpha expression using the given field and operator.
        
        Args:
            field: Data field to use
            operator: Operator to apply
            region: Market region
            
        Returns:
            Valid alpha expression string
        """
        # Updated time window range for better performance
        time_window = random.randint(5, 60)
        
        # Generate expression based on operator type
        if operator in ["ts_delta", "ts_rank", "ts_returns", "ts_std_dev", "ts_zscore", "ts_mean"]:
            return f"{operator}({field}, {time_window})"
        elif operator in ["rank", "zscore", "scale"]:
            if random.choice([True, False]):
                # Nested expression for complexity
                inner_op = random.choice(["ts_delta", "ts_rank", "ts_mean"])
                inner_window = random.randint(5, 30)
                inner_expr = f"{inner_op}({field}, {inner_window})"
                return f"{operator}({inner_expr})"
            else:
                return f"{operator}({field})"
        elif operator in ["correlation", "covariance"]:
            field2 = random.choice([f for f in self.common_fields if f != field])
            return f"{operator}({field}, {field2}, {time_window})"
        elif operator in ["decay_linear", "ts_decay_linear"]:
            return f"{operator}({field}, {time_window})"
        elif operator in ["indneutralize"]:
            return f"{operator}({field}, IndClass.industry)"
        else:
            # Fallback for other operators
            return f"{operator}({field})"
    
    def analyze_simulation_results(self, simulation_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze previous simulation results to explain alpha performance.
        
        Args:
            simulation_data: Dictionary containing simulation results
            
        Returns:
            Analysis results with explanations
        """
        # Extract key metrics
        sharpe = simulation_data.get("sharpe_ratio", 0)
        fitness = simulation_data.get("fitness", 0)
        turnover = simulation_data.get("turnover", 100)
        ic_factor = simulation_data.get("alpha_quality_factor", 0)
        
        # Analyze performance
        analysis = {
            "sharpe_analysis": self._analyze_sharpe(sharpe),
            "fitness_analysis": self._analyze_fitness(fitness),
            "turnover_analysis": self._analyze_turnover(turnover),
            "ic_analysis": self._analyze_ic_factor(ic_factor),
            "weaknesses": self._identify_weaknesses(sharpe, fitness, turnover, ic_factor)
        }
        
        return analysis
    
    def _analyze_sharpe(self, sharpe: float) -> str:
        """Analyze Sharpe ratio performance."""
        if sharpe >= 1.5:
            return f"Excellent Sharpe ratio of {sharpe:.2f} indicates strong risk-adjusted returns."
        elif sharpe >= 1.25:
            return f"Good Sharpe ratio of {sharpe:.2f} meets minimum requirements."
        else:
            return f"Sharpe ratio of {sharpe:.2f} is below target of 1.25, indicating weak risk-adjusted performance."
    
    def _analyze_fitness(self, fitness: float) -> str:
        """Analyze Fitness metric performance."""
        if fitness >= 1.5:
            return f"Strong fitness score of {fitness:.2f} indicates good predictive power."
        elif fitness >= 1.0:
            return f"Fitness score of {fitness:.2f} meets minimum requirements."
        else:
            return f"Fitness score of {fitness:.2f} is below target of 1.0, indicating poor predictive power."
    
    def _analyze_turnover(self, turnover: float) -> str:
        """Analyze turnover performance."""
        if turnover <= 50:
            return f"Excellent turnover of {turnover:.1f}% indicates stable and cost-effective strategy."
        elif turnover <= 70:
            return f"Turnover of {turnover:.1f}% is acceptable but could be improved."
        else:
            return f"High turnover of {turnover:.1f}% exceeds target of 70%, leading to higher transaction costs."
    
    def _analyze_ic_factor(self, ic_factor: float) -> str:
        """Analyze Information Coefficient factor."""
        if ic_factor >= 0.05:
            return f"Strong IC factor of {ic_factor:.3f} indicates good signal predictive power."
        elif ic_factor >= 0.02:
            return f"Moderate IC factor of {ic_factor:.3f} indicates acceptable signal quality."
        else:
            return f"Low IC factor of {ic_factor:.3f} indicates weak signal predictive power."
    
    def _identify_weaknesses(self, sharpe: float, fitness: float, turnover: float, ic_factor: float) -> List[str]:
        """Identify alpha weaknesses based on performance metrics."""
        weaknesses = []
        
        if sharpe < 1.25:
            weaknesses.append("Low risk-adjusted returns - consider adding more diverse factors")
        
        if fitness < 1.0:
            weaknesses.append("Poor predictive power - consider incorporating more predictive signals")
            
        if turnover > 70:
            weaknesses.append("High turnover - implement additional smoothing techniques")
            
        if ic_factor < 0.02:
            weaknesses.append("Low information coefficient - consider improving signal quality")
            
        if not weaknesses:
            weaknesses.append("No significant weaknesses identified - performance meets all targets")
            
        return weaknesses
    
    def propose_new_features(self) -> List[str]:
        """
        Propose new features or pipeline improvements.
        
        Returns:
            List of proposed features
        """
        return [
            "Add drawdown analysis to evaluate maximum peak-to-trough decline",
            "Implement skewness calculation to assess return distribution asymmetry",
            "Add correlation analysis with benchmark indices for market regime understanding",
            "Implement automatic universe selection based on historical performance",
            "Add optimal neutralization method selection (sector vs market vs industry)",
            "Generate multiple alphas in parallel and rank by composite score",
            "Store and compare PnL charts across iterations for visual performance tracking",
            "Add turnover stability metric across market regimes",
            "Implement sub-universe robustness testing",
            "Add yearly performance breakdown for deeper insights",
            "Implement Information Coefficient (IC) validation with bootstrap p-values",
            "Add rolling IC analysis for time-varying signal quality",
            "Include maximum drawdown calculation for risk assessment",
            "Add Sharpe ratio stability across market cycles"
        ]
    
    def generate_improved_alpha(
        self, 
        previous_alpha: str, 
        analysis_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate an improved alpha expression based on previous performance analysis.
        
        Args:
            previous_alpha: Previous alpha expression
            analysis_results: Analysis of previous alpha performance
            
        Returns:
            Improved alpha with detailed explanation
        """
        # Extract weaknesses
        weaknesses = analysis_results.get("weaknesses", [])
        
        # Generate improvements based on weaknesses
        changes = []
        hypothesis = []
        
        # Apply improvements
        improved_alpha = previous_alpha
        
        if any("smoothing" in w.lower() for w in weaknesses):
            # Add smoothing
            improved_alpha = f"ts_decay_linear({improved_alpha}, 20)"
            changes.append("Added 20-day linear decay smoothing to reduce turnover")
            hypothesis.append("Smoothing should reduce transaction costs while maintaining signal quality")
        
        if any("diverse" in w.lower() or "predictive" in w.lower() for w in weaknesses):
            # Add factor combination
            improved_alpha = f"rank({improved_alpha} + ts_delta(close, 5))"
            changes.append("Combined with 5-day price momentum factor for enhanced predictive power")
            hypothesis.append("Multi-factor approach should improve risk-adjusted returns and fitness")
        
        if any("neutralization" in w.lower() for w in weaknesses):
            # Add neutralization
            improved_alpha = f"indneutralize({improved_alpha}, IndClass.industry)"
            changes.append("Added industry neutralization to reduce sector bias")
            hypothesis.append("Neutralization should improve robustness across market conditions")
        
        if any("information" in w.lower() or "ic" in w.lower() for w in weaknesses):
            # Add signal quality improvements
            improved_alpha = f"scale({improved_alpha}, ts_std_dev(close, 10))"
            changes.append("Added volatility scaling to improve signal quality")
            hypothesis.append("Volatility scaling should improve information coefficient by normalizing signals")
        
        # If no specific weaknesses, make general improvements
        if not changes:
            improved_alpha = f"ts_rank({improved_alpha}, 10)"
            changes.append("Added 10-day time-series ranking for signal normalization")
            hypothesis.append("Ranking provides consistent signal scaling across instruments")
        
        return {
            "Alpha Expression": improved_alpha,
            "Hypothesis": ". ".join(hypothesis) if hypothesis else "General improvements for better performance",
            "Implementation": "Applied quantitative transformations to address identified weaknesses",
            "Iteration Changes": ". ".join(changes),
            "New Feature Proposal": random.choice(self.propose_new_features())
        }

def run_alphagen_analysis(previous_alpha: str = None, simulation_results: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Run complete AlphaGen analysis and generate improved alpha.
    
    Args:
        previous_alpha: Previous alpha expression to improve
        simulation_results: Previous simulation results for analysis
        
    Returns:
        JSON response with improved alpha and analysis
    """
    engine = AlphaGenEngine()
    
    # If no previous alpha, generate a new one
    if not previous_alpha:
        previous_alpha = engine.generate_alpha_expression()
    
    # If no simulation results, create mock results
    if not simulation_results:
        simulation_results = {
            "sharpe_ratio": round(random.uniform(0.8, 2.5), 3),
            "fitness": round(random.uniform(0.5, 2.0), 3),
            "turnover": round(random.uniform(40, 90), 1),
            "alpha_quality_factor": round(random.uniform(0.01, 0.1), 3),
            "turnover_stability": round(random.uniform(0.8, 1.0), 3),
            "sub_universe_robustness": round(random.uniform(0.7, 1.0), 3)
        }
        # Add yearly stats
        for year in engine.yearly_stats:
            simulation_results[f"sharpe_{year}"] = round(random.uniform(0.5, 2.0), 3)
            simulation_results[f"fitness_{year}"] = round(random.uniform(0.3, 1.8), 3)
    
    # Analyze performance
    analysis = engine.analyze_simulation_results(simulation_results)
    
    # Generate improved alpha
    improved_alpha = engine.generate_improved_alpha(previous_alpha, analysis)
    
    # Add detailed analysis to the response
    improved_alpha["Performance Analysis"] = {
        "Previous Alpha": previous_alpha,
        "Simulation Results": simulation_results,
        "Sharpe Analysis": analysis["sharpe_analysis"],
        "Fitness Analysis": analysis["fitness_analysis"],
        "Turnover Analysis": analysis["turnover_analysis"],
        "IC Analysis": analysis["ic_analysis"],
        "Identified Weaknesses": analysis["weaknesses"]
    }
    
    return improved_alpha