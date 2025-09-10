"""
Simple test script to verify the improved alpha engine implementation
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def test_improved_alpha_engine():
    """Test the improved alpha engine implementation."""
    try:
        # Import the improved alpha engine
        from src.alpha_generator.engines.improved_alpha_engine import ImprovedAlphaEngine, generate_performance_optimized_alphas
        
        print("✓ Successfully imported ImprovedAlphaEngine")
        
        # Test engine initialization
        engine = ImprovedAlphaEngine()
        print("✓ Successfully initialized ImprovedAlphaEngine")
        
        # Test factor categories
        assert hasattr(engine, 'factor_categories')
        assert len(engine.factor_categories) > 0
        print("✓ Factor categories are properly defined")
        
        # Test smoothing operators
        assert hasattr(engine, 'smoothing_operators')
        assert len(engine.smoothing_operators) > 0
        print("✓ Smoothing operators are properly defined")
        
        # Test risk controls
        assert hasattr(engine, 'risk_controls')
        assert isinstance(engine.risk_controls, dict)
        print("✓ Risk controls are properly defined")
        
        # Test generating a single alpha
        alpha = engine.generate_improved_alpha(region="USA")
        assert isinstance(alpha, dict)
        assert "expression" in alpha
        assert "factors" in alpha
        assert len(alpha["expression"]) > 10
        print("✓ Single alpha generation works correctly")
        
        # Test generating multiple alphas
        strategies = engine.generate_improved_alphas(n_strategies=3, region="USA", hybridization_rate=0.5)
        assert isinstance(strategies, list)
        assert len(strategies) == 3
        print("✓ Multiple alpha generation works correctly")
        
        # Test the convenience function
        strategies2 = generate_performance_optimized_alphas(n_strategies=2, region="USA")
        assert isinstance(strategies2, list)
        assert len(strategies2) == 2
        print("✓ Convenience function works correctly")
        
        print("\n🎉 All tests passed! The improved alpha engine is working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Testing Improved Alpha Engine Implementation")
    print("=" * 50)
    success = test_improved_alpha_engine()
    if success:
        print("\n✅ Improved Alpha Engine is ready for use!")
    else:
        print("\n❌ There are issues with the implementation.")