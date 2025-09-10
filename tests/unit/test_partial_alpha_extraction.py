import unittest
import sys
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent.parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine

class TestPartialAlphaExtraction(unittest.TestCase):
    """Test suite for partial alpha extraction from malformed responses."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = AlphaGenerationEngine()
    
    def test_extract_partial_alphas_from_malformed_response(self):
        """Test extraction of partial alphas from a malformed response."""
        # Simulate a response with unterminated strings like the error we're fixing
        malformed_response = '''[
            {
                "spec": "Test momentum strategy",
                "expression": "ts_rank(ts_delta(close, 5), 10)",
                "metadata": {
                    "strategy_type": "momentum",
                    "region": "USA",
                    "generation": "AI-mixed",
                    "config": {},
                    "constraints": {"whitelist_only": true},
                    "expected_behavior": "Captures short-term price momentum",
                    "risk_notes": "High turnover strategy",
                    "validation": {"syntax_ok": true, "issues": []}
                },
                "sim_settings": {
                    "neutralization": "industry",
                    "decay": 9,
                    "weighting": "scale",
                    "universe": "TOP3000"
                }
            },
            {
                "spec": "Test mean reversion strategy",
                "expression": "scale(zscore(close))",
                "metadata": {
                    "strategy_type": "mean_reversion",
                    "region": "USA",
                    "generation": "AI-mixed",
                    "config": {},
                    "constraints": {"whitelist_only": true},
                    "expected_behavior": "Mean reversion signals",
                    "risk_notes": "Market neutral strategy",
                    "validation": {"syntax_ok": true, "issues": []}
                },
                "sim_settings": {
                    "neutralization": "industry",
                    "decay": 4,
                    "weighting": "scale",
                    "universe": "TOP3000"
                }
            }
        ]'''
        
        # Extract partial alphas
        partial_alphas = self.generator._extract_partial_alphas(malformed_response, "USA")
        
        # Should have extracted at least one alpha
        self.assertGreaterEqual(len(partial_alphas), 1)
        
        # Check that the extracted alphas have the required structure
        for alpha in partial_alphas:
            self.assertIn("spec", alpha)
            self.assertIn("expression", alpha)
            self.assertIn("metadata", alpha)
            self.assertIn("sim_settings", alpha)
    
    def test_extract_partial_alphas_from_incomplete_response(self):
        """Test extraction from an incomplete response with expressions."""
        incomplete_response = '''Some text here
        ts_rank(ts_delta(close, 5), 10)
        scale(zscore(close))
        rank(volume)
        More text here'''
        
        # Extract partial alphas
        partial_alphas = self.generator._extract_partial_alphas(incomplete_response, "USA")
        
        # Should have extracted at least one alpha from the expressions
        self.assertGreaterEqual(len(partial_alphas), 1)
        
        # Check that each alpha has a valid expression
        for alpha in partial_alphas:
            self.assertIn("expression", alpha)
            # Validate the expression
            validation = self.generator._validate_worldquant_expression(alpha["expression"])
            self.assertTrue(validation["syntax_ok"])

if __name__ == '__main__':
    unittest.main()