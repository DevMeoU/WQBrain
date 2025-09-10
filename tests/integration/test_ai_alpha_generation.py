import unittest
import json
import os
import sys
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent.parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine
from alpha_generator.engines.enhanced_alpha_engine import EnhancedAlphaEngine

class TestAlphaGenerationEngine(unittest.TestCase):
    """Test suite for Alpha Generation Engine."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = AlphaGenerationEngine()
        self.enhanced_engine = EnhancedAlphaEngine()
        
    def test_initialization(self):
        """Test system initialization."""
        self.assertIsInstance(self.generator.whitelisted_operators, dict)
        self.assertIsInstance(self.generator.dataset_fields, dict)
        self.assertIsInstance(self.generator.financial_concepts, dict)
        
        # Check that required operator categories exist
        required_categories = ["arithmetic", "mathematical", "statistical", 
                              "time_series", "cross_sectional", "group", "utility"]
        for category in required_categories:
            self.assertIn(category, self.generator.whitelisted_operators)
    
    def test_dataset_fields_loading(self):
        """Test dataset fields are loaded correctly."""
        self.assertIn("USA", self.generator.dataset_fields)
        
        usa_fields = self.generator.dataset_fields["USA"]
        if isinstance(usa_fields, dict):
            self.assertIn("all", usa_fields)
            self.assertGreater(len(usa_fields["all"]), 0)
        else:
            self.assertGreater(len(usa_fields), 0)
    
    def test_seed_alpha_generation(self):
        """Test basic seed alpha generation."""
        concepts = list(self.generator.financial_concepts.keys())
        
        for concept in concepts:
            with self.subTest(concept=concept):
                seed_alpha = self.generator.generate_seed_alpha(concept)
                
                self.assertIn("expression", seed_alpha)
                self.assertIn("concept", seed_alpha)
                self.assertEqual(seed_alpha["concept"], concept)
                self.assertIsInstance(seed_alpha["expression"], str)
                self.assertGreater(len(seed_alpha["expression"]), 0)
    
    def test_alpha_hybridization(self):
        """Test alpha hybridization methods."""
        alpha1 = self.generator.generate_seed_alpha("momentum")
        alpha2 = self.generator.generate_seed_alpha("mean_reversion")
        
        methods = ["linear_combination", "ratio", "conditional", 
                  "correlation_neutralized", "momentum_mean_reversion"]
        
        for method in methods:
            with self.subTest(method=method):
                hybrid = self.generator.hybridize_alphas(alpha1, alpha2, method)
                
                self.assertIn("expression", hybrid)
                self.assertIn("parent_concepts", hybrid)
                self.assertIn("method", hybrid)
                self.assertEqual(hybrid["method"], method)
                self.assertIsInstance(hybrid["expression"], str)
    
    def test_expression_validation(self):
        """Test expression validation functionality."""
        # Test valid expressions
        valid_expressions = [
            "rank(ts_delta(pv1_close, 20))",
            "zscore(ts_std_dev(pv1_volume, 10))",
            "add(multiply(rank(pv1_close), 0.6), multiply(rank(pv1_volume), 0.4))"
        ]
        
        for expr in valid_expressions:
            with self.subTest(expression=expr):
                validation = self.generator.validate_expression(expr)
                self.assertTrue(validation["syntax_ok"], 
                               f"Expression should be valid: {expr}")
        
        # Test invalid expressions
        invalid_expressions = [
            "rank(ts_delta(pv1_close, 20)",  # Missing closing parenthesis
            "mdl175_invalid_operator(pv1_close)",  # Forbidden operator
            "rank_by_side(pv1_close)",  # Forbidden operator
        ]
        
        for expr in invalid_expressions:
            with self.subTest(expression=expr):
                validation = self.generator.validate_expression(expr)
                self.assertFalse(validation["syntax_ok"], 
                                f"Expression should be invalid: {expr}")
    
    def test_complexity_layers(self):
        """Test complexity layer addition."""
        base_expression = "ts_delta(pv1_close, 20)"
        
        layer_types = ["ranking", "zscore", "neutralization", "time_decay", 
                      "volatility_adjust", "momentum_filter", "outlier_filter"]
        
        for layer_type in layer_types:
            with self.subTest(layer=layer_type):
                enhanced = self.generator.add_complexity_layer(base_expression, layer_type)
                self.assertIsInstance(enhanced, str)
                self.assertNotEqual(enhanced, base_expression)
                self.assertIn(base_expression, enhanced)
    
    def test_strategy_generation(self):
        """Test complete strategy generation."""
        strategies = self.generator.generate_alphas(n_strategies=5, region="USA", hybridization_rate=0.4)
        
        self.assertEqual(len(strategies), 5)
        
        # Check each strategy has required fields
        for strategy in strategies:
            self.assertIn("natural_spec", strategy)
            self.assertIn("fast_expression", strategy)
            self.assertIn("metadata", strategy)
            self.assertIn("generation_info", strategy)
            
            # Check metadata structure
            metadata = strategy["metadata"]
            self.assertIn("region", metadata)
            self.assertIn("validation", metadata)
            self.assertIn("expected_behavior", metadata)
            
            # Check validation structure
            validation = metadata["validation"]
            self.assertIn("syntax_ok", validation)
            self.assertIn("issues", validation)
            self.assertIn("warnings", validation)
    
    def test_hybridization_rate(self):
        """Test hybridization rate enforcement."""
        n_strategies = 10
        hybridization_rate = 0.5
        
        strategies = self.generator.generate_alphas(
            n_strategies=n_strategies, 
            hybridization_rate=hybridization_rate
        )
        
        hybrid_count = sum(1 for s in strategies 
                          if s["generation_info"]["type"] == "hybrid_strategy")
        expected_hybrid = int(n_strategies * hybridization_rate)
        
        self.assertEqual(hybrid_count, expected_hybrid)
    
    def test_minimum_hybridization_rate(self):
        """Test minimum hybridization rate enforcement."""
        # Test that hybridization rate below 0.3 is raised to 0.3
        strategies = self.generator.generate_alphas(n_strategies=10, hybridization_rate=0.1)
        
        hybrid_count = sum(1 for s in strategies 
                          if s["generation_info"]["type"] == "hybrid_strategy")
        
        # Should be at least 30% (3 strategies)
        self.assertGreaterEqual(hybrid_count, 3)
    
    def test_strategy_diversity(self):
        """Test strategy diversity across concepts."""
        strategies = self.generator.generate_alphas(n_strategies=15, hybridization_rate=0.4)
        
        # Collect all concepts used
        concepts_used = set()
        for strategy in strategies:
            gen_info = strategy["generation_info"]
            if gen_info["type"] == "hybrid_strategy":
                concepts_used.update(gen_info["parent_concepts"])
            elif gen_info["type"] == "base_strategy":
                concepts_used.add(gen_info["concept"])
        
        # Should use multiple different concepts
        self.assertGreaterEqual(len(concepts_used), 3)
    
    def test_natural_spec_generation(self):
        """Test natural specification generation."""
        expressions = [
            "rank(ts_delta(pv1_close, 20))",
            "zscore(ts_std_dev(pv1_volume, 10))",
            "multiply(rank(pv1_close), sign(ts_delta(pv1_volume, 5)))"
        ]
        
        for expr in expressions:
            with self.subTest(expression=expr):
                metadata = {"expected_behavior": "Test behavior", "region": "USA"}
                natural_spec = self.generator.generate_natural_specification(expr, metadata)
                
                self.assertIsInstance(natural_spec, str)
                self.assertGreater(len(natural_spec), 10)
                self.assertLess(len(natural_spec), 200)  # Should be concise


class TestAdvancedAlphaEngine(unittest.TestCase):
    """Test suite for Advanced Alpha Engine."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.engine = AdvancedAlphaEngine()
    
    def test_advanced_concepts_loading(self):
        """Test advanced concepts are loaded."""
        self.assertIsInstance(self.engine.advanced_concepts, dict)
        
        required_concepts = ["momentum", "mean_reversion", "volatility", "liquidity"]
        for concept in required_concepts:
            self.assertIn(concept, self.engine.advanced_concepts)
            
            concept_data = self.engine.advanced_concepts[concept]
            self.assertIn("subconcepts", concept_data)
            self.assertIn("field_types", concept_data)
    
    def test_sophisticated_alpha_generation(self):
        """Test sophisticated alpha generation."""
        concepts = list(self.engine.advanced_concepts.keys())
        complexities = ["low", "medium", "high"]
        
        for concept in concepts:
            for complexity in complexities:
                with self.subTest(concept=concept, complexity=complexity):
                    alpha = self.engine.generate_sophisticated_alpha(concept, "USA", complexity)
                    
                    self.assertIn("expression", alpha)
                    self.assertIn("concept", alpha)
                    self.assertIn("complexity", alpha)
                    self.assertEqual(alpha["concept"], concept)
                    self.assertEqual(alpha["complexity"], complexity)
    
    def test_advanced_hybridization(self):
        """Test advanced hybridization methods."""
        alpha1 = self.engine.generate_sophisticated_alpha("momentum")
        alpha2 = self.engine.generate_sophisticated_alpha("volatility")
        
        methods = ["intelligent", "orthogonal", "multiplicative"]
        
        for method in methods:
            with self.subTest(method=method):
                hybrid = self.engine.advanced_hybridize(alpha1, alpha2, method)
                
                self.assertIn("expression", hybrid)
                self.assertIn("parent_concepts", hybrid)
                self.assertIn("method", hybrid)
                self.assertEqual(hybrid["method"], method)
    
    def test_advanced_portfolio_generation(self):
        """Test advanced portfolio generation."""
        portfolio = self.engine.generate_advanced_portfolio(n_strategies=8, hybridization_rate=0.5)
        
        self.assertEqual(len(portfolio), 8)
        
        # Check for mix of base and hybrid strategies
        base_count = sum(1 for s in portfolio if s["generation_info"]["type"] == "sophisticated_base")
        hybrid_count = sum(1 for s in portfolio if s["generation_info"]["type"] == "advanced_hybrid")
        
        self.assertGreater(base_count, 0)
        self.assertGreater(hybrid_count, 0)
        self.assertEqual(base_count + hybrid_count, 8)


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete alpha generation system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = AlphaGenerationSystem()
    
    def test_end_to_end_generation(self):
        """Test complete end-to-end alpha generation."""
        strategies = self.generator.generate_alphas(n_strategies=5, region="USA")
        
        # Validate all strategies have complete structure
        for strategy in strategies:
            self.assertIn("natural_spec", strategy)
            self.assertIn("fast_expression", strategy)
            self.assertIn("metadata", strategy)
            
            # Test that natural spec is meaningful
            natural_spec = strategy["natural_spec"]
            self.assertGreater(len(natural_spec.split()), 3)  # At least 4 words
            
            # Test that expression is not empty
            expression = strategy["fast_expression"]
            self.assertGreater(len(expression), 10)
            
            # Test that validation was performed
            validation = strategy["metadata"]["validation"]
            self.assertIsInstance(validation["syntax_ok"], bool)
    
    def test_file_operations(self):
        """Test file saving and loading operations."""
        strategies = self.generator.generate_alphas(n_strategies=3)
        
        # Test saving
        test_output = project_root / "test_strategies.json"
        try:
            saved_path = self.generator.save_strategies_to_file(strategies, str(test_output))
            self.assertTrue(Path(saved_path).exists())
            
            # Test loading
            with open(saved_path, 'r', encoding='utf-8') as f:
                loaded_strategies = json.load(f)
            
            self.assertEqual(len(loaded_strategies), 3)
            
            # Verify structure is preserved
            for strategy in loaded_strategies:
                self.assertIn("alpha_id", strategy)
                self.assertIn("natural_spec", strategy)
                self.assertIn("fast_expression", strategy)
                self.assertIn("metadata", strategy)
                
        finally:
            # Cleanup
            if test_output.exists():
                test_output.unlink()


if __name__ == "__main__":
    # Create a test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestAlphaGenerationSystem))
    suite.addTests(loader.loadTestsFromTestCase(TestAdvancedAlphaEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"TEST SUMMARY")
    print(f"{'='*60}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {(result.testsRun - len(result.failures) - len(result.errors))/result.testsRun:.1%}")
    
    if result.failures:
        print(f"\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print(f"\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback.split('Error:')[-1].strip()}")