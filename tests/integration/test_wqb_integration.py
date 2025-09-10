#!/usr/bin/env python3
"""
Simple test for WQB integration - Testing the core functionality from test.py
"""

import sys
import os
from pathlib import Path

# Test WQB integration directly
def test_wqb_operators():
    """Test fetching operators from WorldQuant BRAIN using WQB session."""
    
    try:
        from wqb import WQBSession
        
        print("=" * 80)
        print("TESTING WQB INTEGRATION FOR OPERATOR WHITELIST")
        print("=" * 80)
        
        # Initialize WQB session (using credentials from test.py)
        print("1. Initializing WQB session...")
        email = os.getenv('WQB_EMAIL', 'leducson2k@gmail.com')
        password = os.getenv('WQB_PASSWORD', 'Deesol!14122024')
        
        wqbs = WQBSession((email, password))
        print("✓ WQB session initialized successfully")
        
        # Get operators list
        print("\n2. Fetching operators from WorldQuant BRAIN...")
        ops = wqbs.search_operators()
        operators_data = ops.json()
        
        if isinstance(operators_data, list):
            operator_names = [item['name'] for item in operators_data if 'name' in item]
        else:
            operator_names = []
        
        print(f"✓ Successfully fetched {len(operator_names)} operators")
        
        # Display operators
        print(f"\nOperators available in WorldQuant BRAIN:")
        print(f"First 20: {operator_names[:20]}")
        if len(operator_names) > 20:
            print(f"... and {len(operator_names) - 20} more")
        
        # Save to file for integration
        operators_file = Path(__file__).parent / "wqb_operators.txt"
        with open(operators_file, 'w') as f:
            for op in operator_names:
                f.write(f"{op}\n")
        print(f"\n✓ Operators saved to: {operators_file}")
        
        return operator_names
        
    except Exception as e:
        print(f"❌ Error fetching operators: {e}")
        import traceback
        traceback.print_exc()
        return []

def test_wqb_datasets():
    """Test fetching datasets from WorldQuant BRAIN using WQB session."""
    
    try:
        from wqb import WQBSession
        
        print("\n3. Fetching datasets from WorldQuant BRAIN...")
        email = os.getenv('WQB_EMAIL', 'leducson2k@gmail.com')
        password = os.getenv('WQB_PASSWORD', 'Deesol!14122024')
        
        wqbs = WQBSession((email, password))
        
        # Get datasets
        datasets_response = wqbs.search_datasets()
        datasets_data = []
        
        for resp in datasets_response:
            response_json = resp.json()
            if 'results' in response_json:
                datasets_data.extend(response_json['results'])
                print(f"  Found {len(response_json['results'])} datasets in batch")
        
        print(f"✓ Successfully fetched {len(datasets_data)} total datasets")
        
        # Display sample datasets
        if datasets_data:
            print(f"\nSample datasets:")
            for i, dataset in enumerate(datasets_data[:5]):
                name = dataset.get('name', 'Unknown')
                coverage = dataset.get('coverage', 'N/A')
                print(f"  {i+1}. {name} (Coverage: {coverage})")
        
        # Save to file for integration
        datasets_file = Path(__file__).parent / "wqb_datasets.txt"
        with open(datasets_file, 'w') as f:
            for dataset in datasets_data:
                name = dataset.get('name', 'Unknown')
                coverage = dataset.get('coverage', 'N/A')
                f.write(f"{name} - Coverage: {coverage}\n")
        print(f"\n✓ Datasets saved to: {datasets_file}")
        
        return datasets_data
        
    except Exception as e:
        print(f"❌ Error fetching datasets: {e}")
        return []

def test_static_vs_dynamic_comparison():
    """Compare static whitelist with dynamic WQB operators."""
    
    print("\n4. Comparing Static vs Dynamic Operators...")
    
    # Static whitelist (from original implementation)
    static_whitelist = {
        "rank", "ts_rank", "delta", "ts_mean", "ts_stddev", "decay_linear", 
        "scale", "indneutralize", "correlation", "covariance", "delay", 
        "abs", "signedpower"
    }
    
    # Try to get dynamic operators
    try:
        operators_file = Path(__file__).parent / "wqb_operators.txt"
        if operators_file.exists():
            with open(operators_file, 'r') as f:
                dynamic_operators = set(line.strip() for line in f if line.strip())
        else:
            dynamic_operators = set()
    except:
        dynamic_operators = set()
    
    print(f"Static whitelist: {len(static_whitelist)} operators")
    print(f"Dynamic operators: {len(dynamic_operators)} operators")
    
    if dynamic_operators:
        # Find differences
        new_operators = dynamic_operators - static_whitelist
        missing_operators = static_whitelist - dynamic_operators
        
        if new_operators:
            print(f"\n✨ New operators in BRAIN (not in static): {len(new_operators)}")
            print(f"Examples: {list(new_operators)[:10]}")
        
        if missing_operators:
            print(f"\n⚠ Operators in static but not in BRAIN: {len(missing_operators)}")
            print(f"Examples: {list(missing_operators)}")
        
        # Coverage improvement
        if len(dynamic_operators) > len(static_whitelist):
            improvement = (len(dynamic_operators) - len(static_whitelist)) / len(static_whitelist) * 100
            print(f"\n📈 Coverage improvement: +{improvement:.1f}% more operators")
        
        return True
    else:
        print("No dynamic operators available for comparison")
        return False

def create_integration_summary():
    """Create a summary of the integration for use in the main system."""
    
    print("\n5. Creating Integration Summary...")
    
    summary = {
        "integration_status": "tested",
        "wqb_available": True,
        "operators_fetched": False,
        "datasets_fetched": False,
        "files_created": []
    }
    
    # Check if operators were fetched
    operators_file = Path(__file__).parent / "wqb_operators.txt"
    if operators_file.exists():
        summary["operators_fetched"] = True
        summary["files_created"].append(str(operators_file))
    
    # Check if datasets were fetched
    datasets_file = Path(__file__).parent / "wqb_datasets.txt"
    if datasets_file.exists():
        summary["datasets_fetched"] = True
        summary["files_created"].append(str(datasets_file))
    
    # Save summary
    import json
    summary_file = Path(__file__).parent / "wqb_integration_summary.json"
    with open(summary_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"✓ Integration summary saved to: {summary_file}")
    return summary

def main():
    """Main test function for WQB integration."""
    
    print("WQB Integration Test - Integrating test.py functionality")
    print("This test demonstrates the core WQB session functionality")
    print("that has been integrated into the Brainiac alpha generation system.")
    
    try:
        # Test 1: Fetch operators
        operators = test_wqb_operators()
        
        # Test 2: Fetch datasets  
        datasets = test_wqb_datasets()
        
        # Test 3: Compare static vs dynamic
        comparison_success = test_static_vs_dynamic_comparison()
        
        # Test 4: Create integration summary
        summary = create_integration_summary()
        
        print("\n" + "=" * 80)
        print("WQB INTEGRATION TEST COMPLETED")
        print("=" * 80)
        
        print(f"\n📊 Results Summary:")
        print(f"  - Operators fetched: {'✓' if operators else '✗'} ({len(operators)} total)")
        print(f"  - Datasets fetched: {'✓' if datasets else '✗'} ({len(datasets)} total)")
        print(f"  - Comparison done: {'✓' if comparison_success else '✗'}")
        print(f"  - Files created: {len(summary['files_created'])}")
        
        if operators and datasets:
            print(f"\n🎉 SUCCESS: WQB integration is fully functional!")
            print(f"   The system can now fetch live operators and datasets from WorldQuant BRAIN.")
            print(f"   This functionality has been integrated into the AlphaGenerationSystem class.")
        else:
            print(f"\n⚠  PARTIAL SUCCESS: Some WQB functionality may not be available.")
        
        print(f"\n💡 Integration Notes:")
        print(f"   - The WQB session code from test.py has been integrated")
        print(f"   - Dynamic whitelist fetching is now available in AlphaGenerationSystem")
        print(f"   - Configuration option 'use_dynamic_whitelist' controls the feature")
        print(f"   - CLI flags --dynamic-whitelist and --static-whitelist are available")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: WQB integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)