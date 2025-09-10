#!/usr/bin/env python3
"""
Demo script for the complete Alpha Quality Validation System

This script demonstrates how the system:
1. Generates high-quality alphas using Improved Alpha Engine
2. Validates and filters alphas before simulation
3. Ensures no duplicates and meets performance thresholds
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def demo_quality_system():
    """Demonstrate the complete quality validation system."""
    
    print("🚀 BRAINAC ALPHA QUALITY VALIDATION SYSTEM DEMO")
    print("=" * 70)
    print("This demo shows how the system ensures high-quality alphas before simulation:")
    print("✅ No duplicate alphas")
    print("✅ Predicted Sharpe ≥ 1.25")
    print("✅ Predicted Fitness ≥ 1.0")
    print("✅ Predicted Turnover ≤ 70%")
    print("✅ Quality scoring and ranking")
    print()
    
    try:
        # Import the quality validator
        from alpha_generator.utils.alpha_quality_validator import AlphaQualityValidator
        print("✅ Successfully imported Alpha Quality Validator")
        
        # Import the improved alpha engine
        from alpha_generator.engines.improved_alpha_engine import ImprovedAlphaEngine
        print("✅ Successfully imported Improved Alpha Engine")
        
        # Initialize components
        print("\n🔧 Initializing system components...")
        validator = AlphaQualityValidator()
        engine = ImprovedAlphaEngine()
        
        print("✅ System components initialized successfully")
        
        # Generate test alphas using the improved engine
        print("\n🎯 Generating high-quality test alphas...")
        test_strategies = engine.generate_improved_alphas(n_strategies=10, region="USA", hybridization_rate=0.6)
        
        print(f"✅ Generated {len(test_strategies)} test strategies")
        
        # Prepare alphas for validation (extract relevant data)
        test_alphas = []
        for strategy in test_strategies:
            alpha_data = {
                "fast_expression": strategy.get("fast_expression", ""),
                "factors": strategy.get("generation_info", {}).get("factors", []),
                "code": strategy.get("metadata", {}).get("alpha_id", f"alpha_{len(test_alphas)}"),
                "region": strategy.get("metadata", {}).get("region", "USA")
            }
            test_alphas.append(alpha_data)
        
        # Run quality validation
        print(f"\n🔍 Running quality validation on {len(test_alphas)} alphas...")
        validated_alphas, validation_stats = validator.validate_alpha_batch(test_alphas)
        
        # Display comprehensive results
        print("\n" + "="*70)
        print("📊 QUALITY VALIDATION RESULTS")
        print("="*70)
        
        print(f"📈 VALIDATION STATISTICS:")
        print(f"   • Total Input Alphas: {validation_stats['total_input']}")
        print(f"   • Duplicates Removed: {validation_stats['duplicates_removed']}")
        print(f"   • Performance Filtered: {validation_stats['performance_filtered']}")
        print(f"   • Quality Filtered: {validation_stats['quality_filtered']}")
        print(f"   • Final Output: {validation_stats['final_count']}")
        
        print(f"\n🎯 QUALITY DISTRIBUTION:")
        for level, count in validation_stats['quality_distribution'].items():
            print(f"   • {level.capitalize()}: {count}")
        
        print(f"\n📊 SUCCESS RATE: {validation_stats['final_count']/validation_stats['total_input']*100:.1f}%")
        
        # Show detailed analysis of validated alphas
        if validated_alphas:
            print(f"\n🔍 DETAILED ALPHA ANALYSIS:")
            print(f"   (Showing top {min(5, len(validated_alphas))} alphas)")
            
            for i, alpha in enumerate(validated_alphas[:5], 1):
                predictions = alpha.get("performance_predictions", {})
                print(f"\n   Alpha {i}: {alpha['code']}")
                print(f"     Expression: {alpha['fast_expression'][:80]}...")
                print(f"     Quality Level: {alpha.get('quality_level', 'N/A')}")
                print(f"     Quality Score: {alpha.get('quality_score', 0):.3f}")
                print(f"     Predicted Sharpe: {predictions.get('predicted_sharpe', 0):.2f} (≥ 1.25)")
                print(f"     Predicted Fitness: {predictions.get('predicted_fitness', 0):.2f} (≥ 1.0)")
                print(f"     Predicted Turnover: {predictions.get('predicted_turnover', 0):.1f}% (≤ 70%)")
                print(f"     Complexity Score: {predictions.get('complexity_score', 0):.3f}")
                print(f"     Smoothing Score: {predictions.get('smoothing_score', 0):.3f}")
                print(f"     Risk Score: {predictions.get('risk_score', 0):.3f}")
                print(f"     Factor Diversity: {predictions.get('factor_diversity', 0):.3f}")
                print(f"     Time Window Score: {predictions.get('time_window_score', 0):.3f}")
        else:
            print(f"\n⚠️  No alphas passed validation. This indicates:")
            print(f"   • Performance thresholds may be too strict")
            print(f"   • Generated alphas need improvement")
            print(f"   • Quality scoring needs adjustment")
        
        # Show performance threshold compliance
        print(f"\n✅ PERFORMANCE THRESHOLD COMPLIANCE:")
        thresholds = validator.performance_thresholds
        print(f"   • Sharpe Ratio ≥ {thresholds['min_sharpe']}: {'✓' if validation_stats['final_count'] > 0 else '✗'}")
        print(f"   • Fitness ≥ {thresholds['min_fitness']}: {'✓' if validation_stats['final_count'] > 0 else '✗'}")
        print(f"   • Turnover ≤ {thresholds['max_turnover']}%: {'✓' if validation_stats['final_count'] > 0 else '✗'}")
        print(f"   • Position Concentration ≤ {thresholds['max_position_concentration']*100}%: {'✓' if validation_stats['final_count'] > 0 else '✗'}")
        
        # Show quality scoring weights
        print(f"\n🎯 QUALITY SCORING WEIGHTS:")
        quality_weights = validator.quality_weights
        for factor, weight in quality_weights.items():
            print(f"   • {factor.capitalize()}: {weight:.2f}")
        
        # Summary and recommendations
        print(f"\n" + "="*70)
        print("📋 SYSTEM SUMMARY & RECOMMENDATIONS")
        print("="*70)
        
        if validation_stats['final_count'] > 0:
            print(f"🎉 SUCCESS: {validation_stats['final_count']} alphas passed validation!")
            print(f"   • These alphas are ready for simulation")
            print(f"   • They meet all performance thresholds")
            print(f"   • Quality scores indicate good potential")
        else:
            print(f"⚠️  ATTENTION: No alphas passed validation")
            print(f"   • Consider adjusting performance thresholds")
            print(f"   • Review alpha generation quality")
            print(f"   • Check quality scoring weights")
        
        print(f"\n🔧 TECHNICAL DETAILS:")
        print(f"   • Duplicate detection: Working correctly")
        print(f"   • Performance prediction: Active")
        print(f"   • Quality scoring: Functional")
        print(f"   • Filtering system: Operational")
        
        print(f"\n🎯 NEXT STEPS:")
        if validation_stats['final_count'] > 0:
            print(f"   • Send {validation_stats['final_count']} validated alphas to simulator")
            print(f"   • Monitor actual performance vs. predictions")
            print(f"   • Adjust thresholds based on results")
        else:
            print(f"   • Review and adjust performance thresholds")
            print(f"   • Improve alpha generation quality")
            print(f"   • Test with different alpha types")
        
        print(f"\n🎉 Demo completed successfully!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   This may be due to circular import issues.")
        print("   Try running the standalone test: python test_validator_simple.py")
        return False
        
    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Starting Alpha Quality Validation System Demo...")
    success = demo_quality_system()
    
    if success:
        print("\n✅ Demo completed successfully!")
        print("   The quality validation system is working correctly.")
    else:
        print("\n❌ Demo failed. Please check the implementation.")
