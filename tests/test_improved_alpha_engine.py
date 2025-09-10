"""
Unit tests for the Improved Alpha Engine

This module tests the key functionality of the improved alpha engine
that addresses performance issues in backtesting.
"""

import unittest
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Standardized path setup
from src.utils.path_setup import standard_setup
standard_setup()

from src.alpha_generator.engines.improved_alpha_engine import ImprovedAlphaEngine, generate_performance_optimized_alphas

class TestImprovedAlphaEngine(unittest.TestCase):
    """Test cases for the Improved Alpha Engine."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.engine = ImprovedAlphaEngine()
    
    def test_engine_initialization(self):
        """Test that the engine initializes correctly."""
        self.assertIsInstance(self.engine, ImprovedAlphaEngine)
        self.assertIsNotNone(self.engine.factor_categories)
        self.assertIsNotNone(self.engine.smoothing_operators)
        self.assertIsNotNone(self.engine.risk_controls)
    
    def test_factor_categories_defined(self):
        """Test that factor categories are properly defined."""
        expected_categories = ["momentum", "mean_reversion", "volatility", "liquidity", "value", "quality"]
        for category in expected_categories:
            self.assertIn(category, self.engine.factor_categories)
            self.assertIn("operators", self.engine.factor_categories[category])
            self.assertIn("default_window", self.engine.factor_categories[category])
            self.assertIn("window_range", self.engine.factor_categories[category])
            self.assertIn("weight", self.engine.factor_categories[category])
    
    def test_generate_improved_alpha(self):
        """Test generation of a single improved alpha."""
        alpha = self.engine.generate_improved_alpha(region="USA")
        
        self.assertIsInstance(alpha, dict)
        self.assertIn("expression", alpha)
        self.assertIn("factors", alpha)
        self.assertIn("region", alpha)
        self.assertEqual(alpha["region"], "USA")
        self.assertIsInstance(alpha["expression"], str)
        self.assertGreater(len(alpha["expression"]), 10)
        self.assertIsInstance(alpha["factors"], dict)
        self.assertGreater(len(alpha["factors"]), 0)
    
    def test_generate_improved_alphas(self):
        """Test generation of multiple improved alphas."""
        strategies = self.engine.generate_improved_alphas(n_strategies=5, region="USA", hybridization_rate=0.4)
        
        self.assertIsInstance(strategies, list)
        self.assertEqual(len(strategies), 5)
        
        for strategy in strategies:
            self._validate_strategy_structure(strategy)
    
    def test_generate_performance_optimized_alphas_function(self):
        """Test the convenience function for generating optimized alphas."""
        strategies = generate_performance_optimized_alphas(n_strategies=3, region="USA")
        
        self.assertIsInstance(strategies, list)
        self.assertEqual(len(strategies), 3)
        
        for strategy in strategies:
            self._validate_strategy_structure(strategy)
    
    def _validate_strategy_structure(self, strategy):
        """Helper method to validate strategy structure."""
        # Check basic structure
        self.assertIn("natural_spec", strategy)
        self.assertIn("fast_expression", strategy)
        self.assertIn("metadata", strategy)
        self.assertIn("generation_info", strategy)
        
        # Check expression
        self.assertIsInstance(strategy["fast_expression"], str)
        self.assertGreater(len(strategy["fast_expression"]), 10)
        
        # Check metadata
        metadata = strategy["metadata"]
        self.assertIn("validation", metadata)
        self.assertIn("performance_projections", metadata)
        
        # Check performance projections
        projections = metadata["performance_projections"]
        self.assertIn("expected_sharpe", projections)
        self.assertIn("expected_fitness", projections)
        self.assertIn("expected_turnover", projections)
        self.assertIn("position_concentration", projections)
        
        # Check that performance projections meet minimum requirements
        self.assertGreaterEqual(projections["expected_sharpe"], 1.25)
        self.assertGreaterEqual(projections["expected_fitness"], 1.0)
        self.assertLessEqual(projections["expected_turnover"], 70.0)
        
        # Check generation info
        gen_info = strategy["generation_info"]
        self.assertIn("type", gen_info)
        self.assertIn("smoothing_applied", gen_info)
        self.assertIn("risk_controls_applied", gen_info)
        self.assertTrue(gen_info["smoothing_applied"])
        self.assertTrue(gen_info["risk_controls_applied"])

if __name__ == "__main__":
    unittest.main()