"""
Unit tests for the AlphaGen engine
"""

import unittest
import sys
from pathlib import Path

# Add src to path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from alpha_generator.engines.alphagen_engine import AlphaGenEngine, run_alphagen_analysis

class TestAlphaGenEngine(unittest.TestCase):
    """Test cases for the AlphaGen engine."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.engine = AlphaGenEngine()
    
    def test_generate_alpha_expression(self):
        """Test alpha expression generation."""
        data_fields = ["close", "volume", "returns"]
        operators = ["rank", "ts_rank", "ts_mean"]
        
        expression = self.engine.generate_alpha_expression(data_fields, operators)
        
        # Check that expression is a string
        self.assertIsInstance(expression, str)
        
        # Check that expression is not empty
        self.assertGreater(len(expression), 0)
        
        # Check that expression contains valid components
        self.assertTrue(any(op in expression for op in operators))
        self.assertTrue(any(field in expression for field in data_fields))
    
    def test_analyze_simulation_results(self):
        """Test simulation results analysis."""
        simulation_data = {
            "sharpe_ratio": 1.5,
            "fitness": 1.2,
            "turnover": 60.0
        }
        
        analysis = self.engine.analyze_simulation_results(simulation_data)
        
        # Check that analysis contains expected keys
        self.assertIn("sharpe_analysis", analysis)
        self.assertIn("fitness_analysis", analysis)
        self.assertIn("turnover_analysis", analysis)
        self.assertIn("weaknesses", analysis)
        
        # Check that analysis results are strings
        self.assertIsInstance(analysis["sharpe_analysis"], str)
        self.assertIsInstance(analysis["fitness_analysis"], str)
        self.assertIsInstance(analysis["turnover_analysis"], str)
        self.assertIsInstance(analysis["weaknesses"], list)
    
    def test_propose_new_features(self):
        """Test new feature proposals."""
        features = self.engine.propose_new_features()
        
        # Check that features is a list
        self.assertIsInstance(features, list)
        
        # Check that there are features proposed
        self.assertGreater(len(features), 0)
        
        # Check that each feature is a string
        for feature in features:
            self.assertIsInstance(feature, str)
    
    def test_generate_improved_alpha(self):
        """Test improved alpha generation."""
        previous_alpha = "rank(ts_mean(close, 20))"
        analysis_results = {
            "weaknesses": ["High turnover - implement additional smoothing techniques"]
        }
        
        improved = self.engine.generate_improved_alpha(previous_alpha, analysis_results)
        
        # Check that improved alpha contains expected keys
        expected_keys = ["Alpha Expression", "Hypothesis", "Implementation", "Iteration Changes", "New Feature Proposal"]
        for key in expected_keys:
            self.assertIn(key, improved)
        
        # Check that values are of correct types
        self.assertIsInstance(improved["Alpha Expression"], str)
        self.assertIsInstance(improved["Hypothesis"], str)
        self.assertIsInstance(improved["Implementation"], str)
        self.assertIsInstance(improved["Iteration Changes"], str)
        self.assertIsInstance(improved["New Feature Proposal"], str)
    
    def test_run_alphagen_analysis(self):
        """Test complete AlphaGen analysis."""
        previous_alpha = "rank(ts_mean(close, 20))"
        simulation_results = {
            "sharpe_ratio": 1.3,
            "fitness": 1.1,
            "turnover": 65.0
        }
        
        result = run_alphagen_analysis(previous_alpha, simulation_results)
        
        # Check that result contains expected keys
        expected_keys = [
            "Alpha Expression", "Hypothesis", "Implementation", 
            "Iteration Changes", "New Feature Proposal", "Performance Analysis"
        ]
        for key in expected_keys:
            self.assertIn(key, result)
        
        # Check that Performance Analysis contains expected sub-keys
        perf_analysis = result["Performance Analysis"]
        self.assertIn("Previous Alpha", perf_analysis)
        self.assertIn("Simulation Results", perf_analysis)
        self.assertIn("Sharpe Analysis", perf_analysis)
        self.assertIn("Fitness Analysis", perf_analysis)
        self.assertIn("Turnover Analysis", perf_analysis)
        self.assertIn("Identified Weaknesses", perf_analysis)

if __name__ == "__main__":
    unittest.main()