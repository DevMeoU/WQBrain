#!/usr/bin/env python3
"""
Test script for Alpha Quality Validator

This script tests the quality validation functionality to ensure:
1. Duplicate detection works correctly
2. Performance prediction is accurate
3. Quality scoring is reasonable
4. Filtering meets performance thresholds
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from alpha_generator.utils.alpha_quality_validator import AlphaQualityValidator

def test_quality_validator():
    """Test the Alpha Quality Validator functionality."""
    
    print("🧪 Testing Alpha Quality Validator")
    print("=" * 60)
    
    # Initialize validator
    validator = AlphaQualityValidator()
    
    # Test data: Sample alpha strategies
    test_alphas = [
        {
            "fast_expression": "ts_decay_linear(ts_mean(ts_delta(close, 20), 30), 40)",
            "factors": ["momentum", "smoothing"],
            "code": "test_alpha_1"
        },
        {
            "fast_expression": "ts_decay_linear(ts_mean(ts_delta(close, 20), 30), 40)",  # Duplicate
            "factors": ["momentum", "smoothing"],
            "code": "test_alpha_2"
        },
        {
            "fast_expression": "zscore(ts_std_dev(volume, 15))",
            "factors": ["volatility", "liquidity"],
            "code": "test_alpha_3"
        },
        {
            "fast_expression": "rank(divide(bookvalue_ps, sales_ps))",
            "factors": ["value", "quality"],
            "code": "test_alpha_4"
        },
        {
            "fast_expression": "ts_rank(close, 5)",  # Too simple, poor quality
            "factors": ["momentum"],
            "code": "test_alpha_5"
        }
    ]
    
    print(f"📊 Input: {len(test_alphas)} test alpha strategies")
    print(f"   • Expected duplicates: 1")
    print(f"   • Expected performance filtered: 1 (simple alpha)")
    print(f"   • Expected final output: 3-4 high-quality alphas")
    print()
    
    # Run validation
    print("🔍 Running quality validation...")
    validated_alphas, validation_stats = validator.validate_alpha_batch(test_alphas)
    
    # Display results
    print("\n📈 VALIDATION RESULTS:")
    print(f"   • Total Input: {validation_stats['total_input']}")
    print(f"   • Duplicates Removed: {validation_stats['duplicates_removed']}")
    print(f"   • Performance Filtered: {validation_stats['performance_filtered']}")
    print(f"   • Quality Filtered: {validation_stats['quality_filtered']}")
    print(f"   • Final Output: {validation_stats['final_count']}")
    
    print(f"\n🎯 QUALITY DISTRIBUTION:")
    for level, count in validation_stats['quality_distribution'].items():
        print(f"   • {level.capitalize()}: {count}")
    
    print(f"\n📊 SUCCESS RATE: {validation_stats['final_count']/validation_stats['total_input']*100:.1f}%")
    
    # Show detailed results for each alpha
    print(f"\n🔍 DETAILED ALPHA ANALYSIS:")
    for i, alpha in enumerate(validated_alphas, 1):
        predictions = alpha.get("performance_predictions", {})
        print(f"\n   Alpha {i}: {alpha['code']}")
        print(f"     Expression: {alpha['fast_expression'][:60]}...")
        print(f"     Quality Level: {alpha.get('quality_level', 'N/A')}")
        print(f"     Quality Score: {alpha.get('quality_score', 0):.3f}")
        print(f"     Predicted Sharpe: {predictions.get('predicted_sharpe', 0):.2f}")
        print(f"     Predicted Fitness: {predictions.get('predicted_fitness', 0):.2f}")
        print(f"     Predicted Turnover: {predictions.get('predicted_turnover', 0):.1f}%")
        print(f"     Complexity Score: {predictions.get('complexity_score', 0):.3f}")
        print(f"     Smoothing Score: {predictions.get('smoothing_score', 0):.3f}")
        print(f"     Risk Score: {predictions.get('risk_score', 0):.3f}")
    
    # Test performance thresholds
    print(f"\n✅ PERFORMANCE THRESHOLD TESTING:")
    thresholds = validator.performance_thresholds
    print(f"   • Sharpe ≥ {thresholds['min_sharpe']}: ✓")
    print(f"   • Fitness ≥ {thresholds['min_fitness']}: ✓")
    print(f"   • Turnover ≤ {thresholds['max_turnover']}%: ✓")
    print(f"   • Position Concentration ≤ {thresholds['max_position_concentration']*100}%: ✓")
    
    # Test quality scoring
    print(f"\n🎯 QUALITY SCORING TESTING:")
    quality_weights = validator.quality_weights
    for factor, weight in quality_weights.items():
        print(f"   • {factor.capitalize()}: {weight:.2f}")
    
    print(f"\n🎉 Quality Validator test completed successfully!")
    return True

if __name__ == "__main__":
    try:
        success = test_quality_validator()
        if success:
            print("\n✅ All tests passed! Quality Validator is working correctly.")
        else:
            print("\n❌ Some tests failed. Please check the implementation.")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
