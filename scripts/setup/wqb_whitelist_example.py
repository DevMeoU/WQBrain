#!/usr/bin/env python3
"""
Example: Using Dynamic Whitelist with WorldQuant BRAIN Integration

This example shows how to use the integrated WQB session functionality
from test.py to get live operators and datasets from WorldQuant BRAIN.
"""

import sys
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.generators.ai_alpha_generator import AlphaGenerationSystem

def example_basic_usage():
    """Basic example of using dynamic whitelist."""
    
    print("=== Basic Dynamic Whitelist Usage ===")
    
    # Initialize with dynamic whitelist (default)
    generator = AlphaGenerationSystem(use_dynamic_whitelist=True)
    
    # Get current whitelist
    whitelist = generator.get_worldquant_whitelist()
    print(f"Available operators: {len(whitelist)}")
    print(f"First 10 operators: {sorted(list(whitelist))[:10]}")
    
    # Validate an expression
    test_expr = "rank(ts_mean(close, 20))"
    validation = generator._validate_worldquant_expression(test_expr)
    
    print(f"\nValidation of '{test_expr}':")
    print(f"  Valid: {validation['syntax_ok']}")
    print(f"  Source: {validation.get('whitelist_source', 'unknown')}")
    print(f"  Operators checked: {validation.get('operators_checked', 0)}")

def example_worldquant_generation():
    """Example of generating alphas with dynamic whitelist."""
    
    print("\n=== WorldQuant Alpha Generation with Dynamic Whitelist ===")
    
    # Generate alphas using the integrated system
    generator = AlphaGenerationSystem(use_dynamic_whitelist=True)
    
    # Generate 3 strategies
    strategies = generator.generate_worldquant_alphas(n_strategies=3, region="USA")
    
    print(f"Generated {len(strategies)} strategies:")
    
    for i, strategy in enumerate(strategies, 1):
        print(f"\nStrategy {i}:")
        print(f"  Natural Spec: {strategy['natural_spec']}")
        print(f"  Expression: {strategy['fast_expression']}")
        
        validation = strategy['metadata']['validation']
        source = validation.get('whitelist_source', 'unknown')
        print(f"  Validation: {'✓' if validation['syntax_ok'] else '✗'} using {source} whitelist")

def example_cli_usage():
    """Show CLI usage examples with dynamic whitelist."""
    
    print("\n=== CLI Usage Examples ===")
    
    print("# Use dynamic whitelist (default):")
    print("python src/alpha_generator/generators/ai_alpha_cli.py --worldquant -n 5 --dynamic-whitelist")
    
    print("\n# Force static whitelist:")
    print("python src/alpha_generator/generators/ai_alpha_cli.py --worldquant -n 5 --static-whitelist")
    
    print("\n# Use dynamic in verbose mode:")
    print("python src/alpha_generator/generators/ai_alpha_cli.py --worldquant -n 5 --dynamic-whitelist --verbose")

def example_configuration():
    """Show configuration options for dynamic whitelist."""
    
    print("\n=== Configuration Options ===")
    
    config_example = '''
{
  "generation": {
    "use_worldquant_format": true,
    "use_dynamic_whitelist": true,
    ...
  }
}
'''
    
    print("Configuration file (config/ai_alpha_generation.json):")
    print(config_example)
    
    print("Environment variables for WQB credentials:")
    print("  export WQB_EMAIL='your_email@example.com'")
    print("  export WQB_PASSWORD='your_password'")

def main():
    """Main example function."""
    
    print("Dynamic Whitelist Integration Examples")
    print("=" * 50)
    print("This demonstrates the integration of WQB session functionality")
    print("from test.py into the Brainiac alpha generation system.")
    
    try:
        # Example 1: Basic usage
        example_basic_usage()
        
        # Example 2: WorldQuant generation
        example_worldquant_generation()
        
        # Example 3: CLI usage
        example_cli_usage()
        
        # Example 4: Configuration
        example_configuration()
        
        print("\n" + "=" * 50)
        print("✓ All examples completed successfully!")
        print("\nKey Benefits of Dynamic Whitelist Integration:")
        print("  • Always up-to-date operator list from WorldQuant BRAIN")
        print("  • Automatic validation against current BRAIN capabilities")
        print("  • Seamless fallback to static list when WQB unavailable")
        print("  • Live dataset information for better alpha generation")
        
    except Exception as e:
        print(f"❌ Error in examples: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()