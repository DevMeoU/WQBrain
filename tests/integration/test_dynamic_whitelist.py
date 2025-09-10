#!/usr/bin/env python3
"""
Test script for Dynamic Whitelist Integration with WorldQuant BRAIN.
This script demonstrates the integration of the WQB session code from test.py
to dynamically fetch operators and datasets from WorldQuant BRAIN.
"""

import sys
import os
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.generators.ai_alpha_generator import AlphaGenerationSystem

def test_dynamic_operator_fetching():
    """Test dynamic operator fetching from WorldQuant BRAIN."""
    
    print("=" * 80)
    print("TESTING DYNAMIC OPERATOR WHITELIST INTEGRATION")
    print("=" * 80)
    
    print("\n1. Testing Static Whitelist (Fallback Mode)")
    print("-" * 50)
    
    # Initialize with static whitelist
    generator_static = AlphaGenerationSystem(use_dynamic_whitelist=False)
    static_whitelist = generator_static.get_worldquant_whitelist()
    
    print(f"Static whitelist contains {len(static_whitelist)} operators:")
    print(f"Operators: {sorted(static_whitelist)}")
    
    print("\n2. Testing Dynamic Whitelist (Live from BRAIN)")
    print("-" * 50)
    
    # Initialize with dynamic whitelist
    generator_dynamic = AlphaGenerationSystem(use_dynamic_whitelist=True)
    dynamic_whitelist = generator_dynamic.get_worldquant_whitelist()
    
    print(f"Dynamic whitelist contains {len(dynamic_whitelist)} operators:")
    if len(dynamic_whitelist) > len(static_whitelist):
        print("✓ Successfully fetched live operators from WorldQuant BRAIN")
        print(f"Additional operators found: {len(dynamic_whitelist) - len(static_whitelist)}")
        
        # Show some new operators
        new_operators = dynamic_whitelist - static_whitelist
        if new_operators:
            print(f"New operators: {sorted(list(new_operators))[:10]}...")  # Show first 10
    else:
        print("⚠ Using static fallback (WQB connection may not be available)")
        print(f"Operators: {sorted(dynamic_whitelist)}")
    
    return generator_dynamic, dynamic_whitelist

def test_dynamic_dataset_fetching():
    """Test dynamic dataset fetching from WorldQuant BRAIN."""
    
    print("\n3. Testing Dynamic Dataset Fetching")
    print("-" * 50)
    
    generator = AlphaGenerationSystem(use_dynamic_whitelist=True)
    datasets = generator.get_available_datasets()
    
    if datasets:
        print(f"✓ Successfully fetched {len(datasets)} datasets from WorldQuant BRAIN")
        
        # Show some dataset information
        for i, dataset in enumerate(datasets[:5]):  # Show first 5
            name = dataset.get('name', 'Unknown')
            coverage = dataset.get('coverage', 'N/A')
            print(f"  {i+1}. {name} (Coverage: {coverage})")
        
        if len(datasets) > 5:
            print(f"  ... and {len(datasets) - 5} more datasets")
    else:
        print("⚠ No datasets fetched (WQB connection may not be available)")
    
    return datasets

def test_validation_with_dynamic_whitelist():
    """Test expression validation using dynamic whitelist."""
    
    print("\n4. Testing Expression Validation with Dynamic Whitelist")
    print("-" * 50)
    
    generator = AlphaGenerationSystem(use_dynamic_whitelist=True)
    
    # Test expressions
    test_expressions = [
        "rank(ts_mean(close, 20))",           # Should be valid
        "ts_rank(delta(close, 5))",          # Should be valid
        "correlation(close, volume)",         # Should be valid
        "mean(close, 20)",                    # Should be invalid (forbidden)
        "trade_when(close > 100, 1, 0)",     # Should be invalid (forbidden)
        "some_unknown_function(close)"       # Should be invalid (not in whitelist)
    ]
    
    print("Expression validation results:")
    for expr in test_expressions:
        validation = generator._validate_worldquant_expression(expr)
        status = "✓" if validation['syntax_ok'] else "✗"
        source = validation.get('whitelist_source', 'unknown')
        ops_checked = validation.get('operators_checked', 0)
        
        print(f"  {status} {expr}")
        print(f"    Source: {source} whitelist ({ops_checked} operators)")
        
        if validation['issues']:
            print(f"    Issues: {validation['issues']}")
        if validation['warnings']:
            print(f"    Warnings: {validation['warnings']}")
        print()

def test_worldquant_generation_with_dynamic():
    """Test WorldQuant alpha generation with dynamic operators."""
    
    print("\n5. Testing WorldQuant Generation with Dynamic Operators")
    print("-" * 50)
    
    generator = AlphaGenerationSystem(use_dynamic_whitelist=True)
    
    try:
        strategies = generator.generate_worldquant_alphas(n_strategies=3, region="USA")
        print(f"✓ Successfully generated {len(strategies)} strategies")
        
        for i, strategy in enumerate(strategies, 1):
            print(f"\nStrategy {i}:")
            print(f"  Spec: {strategy['natural_spec']}")
            print(f"  Expression: {strategy['fast_expression']}")
            
            validation = strategy['metadata']['validation']
            print(f"  Valid: {'✓' if validation['syntax_ok'] else '✗'}")
            
            # Show whitelist info
            source = validation.get('whitelist_source', 'unknown')
            ops_checked = validation.get('operators_checked', 0)
            print(f"  Whitelist: {source} ({ops_checked} operators)")
            
            if validation['issues']:
                print(f"  Issues: {validation['issues']}")
        
    except Exception as e:
        print(f"✗ Generation failed: {e}")

def compare_static_vs_dynamic():
    """Compare static vs dynamic whitelist performance."""
    
    print("\n6. Comparing Static vs Dynamic Whitelist Performance")
    print("-" * 50)
    
    import time
    
    # Test static
    start_time = time.time()
    generator_static = AlphaGenerationSystem(use_dynamic_whitelist=False)
    static_whitelist = generator_static.get_worldquant_whitelist()
    static_time = time.time() - start_time
    
    # Test dynamic
    start_time = time.time()
    generator_dynamic = AlphaGenerationSystem(use_dynamic_whitelist=True)
    dynamic_whitelist = generator_dynamic.get_worldquant_whitelist()
    dynamic_time = time.time() - start_time
    
    print(f"Static whitelist:  {len(static_whitelist):3d} operators, {static_time:.3f}s")
    print(f"Dynamic whitelist: {len(dynamic_whitelist):3d} operators, {dynamic_time:.3f}s")
    
    if len(dynamic_whitelist) > len(static_whitelist):
        coverage_improvement = (len(dynamic_whitelist) - len(static_whitelist)) / len(static_whitelist) * 100
        print(f"Coverage improvement: +{coverage_improvement:.1f}% more operators")
    
    # Performance recommendation
    if dynamic_time > static_time * 5:  # If dynamic is 5x slower
        print("💡 Recommendation: Use static whitelist for fast prototyping")
        print("   Use dynamic whitelist for production to ensure latest operators")
    else:
        print("💡 Recommendation: Dynamic whitelist offers good performance with better coverage")

def main():
    """Main test function."""
    
    print("Starting Dynamic Whitelist Integration Tests...")
    print("This test demonstrates the integration of WQB session code from test.py")
    print("to dynamically fetch operators and datasets from WorldQuant BRAIN.")
    
    try:
        # Test 1: Dynamic operator fetching
        generator, whitelist = test_dynamic_operator_fetching()
        
        # Test 2: Dynamic dataset fetching
        datasets = test_dynamic_dataset_fetching()
        
        # Test 3: Validation with dynamic whitelist
        test_validation_with_dynamic_whitelist()
        
        # Test 4: WorldQuant generation with dynamic
        test_worldquant_generation_with_dynamic()
        
        # Test 5: Performance comparison
        compare_static_vs_dynamic()
        
        print("\n" + "=" * 80)
        print("DYNAMIC WHITELIST INTEGRATION TESTS COMPLETED")
        print("=" * 80)
        
        # Summary
        print(f"\n📊 Test Summary:")
        print(f"  - Dynamic operators: {len(whitelist)} available")
        print(f"  - Dynamic datasets: {len(datasets) if datasets else 0} available")
        print(f"  - Integration status: {'✓ Active' if generator.use_dynamic_whitelist and generator._dynamic_operators_cache else '⚠ Fallback'}")
        
        if generator.use_dynamic_whitelist and generator._dynamic_operators_cache:
            print(f"\n🎉 SUCCESS: Dynamic whitelist integration is working!")
            print(f"   The system is now using live operators from WorldQuant BRAIN.")
        else:
            print(f"\n⚠  INFO: Using static fallback mode.")
            print(f"   Install WQB package and ensure credentials for dynamic mode.")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: Tests failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)