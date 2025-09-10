#!/usr/bin/env python3

import argparse
import json
import sys
import os
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from src.alpha_generator.generators.ai_alpha_generator import AlphaGenerationSystem
from src.alpha_generator.utils.logger import get_logger

logger = get_logger(__name__)

def print_strategy_summary(strategies):
    """Print a summary of generated strategies."""
    
    total_strategies = len(strategies)
    valid_strategies = sum(1 for s in strategies if s["metadata"]["validation"]["syntax_ok"])
    hybrid_strategies = sum(1 for s in strategies if s["generation_info"]["type"] == "hybrid_strategy")
    
    print(f"\n{'='*60}")
    print(f"ALPHA GENERATION SUMMARY")
    print(f"{'='*60}")
    print(f"Total Strategies Generated: {total_strategies}")
    print(f"Valid Strategies: {valid_strategies}")
    print(f"Invalid Strategies: {total_strategies - valid_strategies}")
    print(f"Hybrid Strategies: {hybrid_strategies}")
    print(f"Base Strategies: {total_strategies - hybrid_strategies}")
    print(f"Success Rate: {valid_strategies/total_strategies:.1%}")

def print_detailed_strategies(strategies, show_invalid=False):
    """Print detailed information about generated strategies."""
    
    print(f"\n{'='*80}")
    print(f"DETAILED STRATEGY LISTING")
    print(f"{'='*80}")
    
    for i, strategy in enumerate(strategies, 1):
        # Skip invalid strategies unless explicitly requested
        if not strategy["metadata"]["validation"]["syntax_ok"] and not show_invalid:
            continue
            
        status = "✓ VALID" if strategy["metadata"]["validation"]["syntax_ok"] else "✗ INVALID"
        print(f"\n[Strategy {i:02d}] {status}")
        print(f"{'─'*50}")
        
        print(f"Natural Spec: {strategy['natural_spec']}")
        print(f"Fast Expression: {strategy['fast_expression']}")
        
        # Metadata
        metadata = strategy['metadata']
        print(f"Region: {metadata['region']}")
        print(f"Universe: {metadata['universe']}")
        print(f"Expected Behavior: {metadata['expected_behavior']}")
        
        # Generation info
        gen_info = strategy['generation_info']
        print(f"Generation Type: {gen_info['type']}")
        
        if gen_info['type'] == 'hybrid_strategy':
            if 'parent_concepts' in gen_info:
                print(f"Parent Concepts: {', '.join(gen_info['parent_concepts'])}")
            if 'hybridization_method' in gen_info:
                print(f"Hybridization Method: {gen_info['hybridization_method']}")
        elif gen_info['type'] == 'base_strategy':
            print(f"Base Concept: {gen_info['concept']}")
        
        # WorldQuant simulation settings if available
        if 'sim_settings' in strategy:
            sim = strategy['sim_settings']
            print(f"Simulation Settings:")
            print(f"  Neutralization: {sim.get('neutralization', 'N/A')}")
            print(f"  Decay: {sim.get('decay', 'N/A')}")
            print(f"  Universe: {sim.get('universe', 'N/A')}")
        
        # Validation details
        validation = metadata['validation']
        if validation['warnings']:
            print(f"⚠️  Warnings: {'; '.join(validation['warnings'])}")
        
        if validation['issues']:
            print(f"❌ Issues: {'; '.join(validation['issues'])}")

def export_to_csv(strategies, output_path):
    """Export strategies to CSV format."""
    import csv
    
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = [
            'alpha_id', 'natural_spec', 'fast_expression', 'region', 'universe',
            'expected_behavior', 'generation_type', 'is_valid', 'validation_issues',
            'validation_warnings', 'risk_notes'
        ]
        
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for i, strategy in enumerate(strategies, 1):
            metadata = strategy['metadata']
            validation = metadata['validation']
            gen_info = strategy['generation_info']
            
            writer.writerow({
                'alpha_id': f"ai_generated_{i:03d}",
                'natural_spec': strategy['natural_spec'],
                'fast_expression': strategy['fast_expression'],
                'region': metadata['region'],
                'universe': metadata['universe'],
                'expected_behavior': metadata['expected_behavior'],
                'generation_type': gen_info['type'],
                'is_valid': validation['syntax_ok'],
                'validation_issues': '; '.join(validation['issues']),
                'validation_warnings': '; '.join(validation['warnings']),
                'risk_notes': metadata['risk_notes']
            })
    
    print(f"Strategies exported to CSV: {output_path}")

def export_for_simulation(strategies, output_path):
    """Export strategies in format suitable for simulation pipeline."""
    
    # Filter only valid strategies
    valid_strategies = [s for s in strategies if s["metadata"]["validation"]["syntax_ok"]]
    
    simulation_format = []
    for i, strategy in enumerate(valid_strategies, 1):
        sim_strategy = {
            "alpha_id": f"ai_generated_{i:03d}",
            "name": f"AI Generated Alpha {i:03d}",
            "description": strategy['natural_spec'],
            "region": strategy['metadata']['region'],
            "fast_expression": strategy['fast_expression'],
            "config": strategy['metadata']['config'],
            "expected_behavior": strategy['metadata']['expected_behavior'],
            "generation_method": strategy['metadata']['generation']
        }
        simulation_format.append(sim_strategy)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(simulation_format, f, indent=2, ensure_ascii=False)
    
    print(f"Valid strategies exported for simulation: {output_path}")
    print(f"Exported {len(valid_strategies)} out of {len(strategies)} total strategies")

def main():
    parser = argparse.ArgumentParser(
        description="AI-driven Alpha Generation System for Quantitative Finance",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ai_alpha_cli.py -n 20 --region USA --hybridization 0.4
  python ai_alpha_cli.py -n 10 --region CHN --output strategies.json --detailed
  python ai_alpha_cli.py -n 15 --export-csv results.csv --export-sim sim_ready.json
  python ai_alpha_cli.py -n 5 --concepts momentum,volatility --show-invalid
        """
    )
    
    # Core generation parameters
    parser.add_argument(
        "-n", "--num-strategies",
        type=int,
        default=10,
        help="Number of strategies to generate (default: 10)"
    )
    
    parser.add_argument(
        "--region",
        choices=["USA", "CHN"],
        default="USA",
        help="Market region for strategy generation (default: USA)"
    )
    
    parser.add_argument(
        "--hybridization",
        type=float,
        default=0.3,
        help="Hybridization rate (0.0-1.0, minimum 0.3) (default: 0.3)"
    )
    
    parser.add_argument(
        "--concepts",
        type=str,
        help="Comma-separated list of financial concepts to focus on (momentum,mean_reversion,volatility,liquidity,value,quality)"
    )
    
    # Generation method
    parser.add_argument(
        "--worldquant",
        action="store_true",
        help="Use WorldQuant FAST EXPRESSION format generation"
    )
    
    parser.add_argument(
        "--dynamic-whitelist",
        action="store_true",
        help="Use dynamic operator whitelist from WorldQuant BRAIN (requires WQB package)"
    )
    
    parser.add_argument(
        "--static-whitelist",
        action="store_true",
        help="Force use of static operator whitelist (faster, no WQB required)"
    )
    
    # Output options
    parser.add_argument(
        "-o", "--output",
        type=str,
        help="Output JSON file path (default: auto-generated timestamp)"
    )
    
    parser.add_argument(
        "--export-csv",
        type=str,
        help="Export strategies to CSV file"
    )
    
    parser.add_argument(
        "--export-sim",
        type=str,
        help="Export valid strategies in simulation-ready format"
    )
    
    # Display options
    parser.add_argument(
        "--detailed",
        action="store_true",
        help="Show detailed strategy information"
    )
    
    parser.add_argument(
        "--show-invalid",
        action="store_true",
        help="Include invalid strategies in detailed output"
    )
    
    parser.add_argument(
        "--summary-only",
        action="store_true",
        help="Show only summary, no individual strategies"
    )
    
    # Advanced options
    parser.add_argument(
        "--seed",
        type=int,
        help="Random seed for reproducible generation"
    )
    
    parser.add_argument(
        "--min-complexity",
        action="store_true",
        help="Generate simpler strategies with minimal complexity layers"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.hybridization < 0.0 or args.hybridization > 1.0:
        print("Error: Hybridization rate must be between 0.0 and 1.0")
        sys.exit(1)
    
    if args.num_strategies < 1 or args.num_strategies > 100:
        print("Error: Number of strategies must be between 1 and 100")
        sys.exit(1)
    
    # Set random seed if provided
    if args.seed:
        import random
        random.seed(args.seed)
        print(f"Using random seed: {args.seed}")
    
    # Determine whitelist preference
    use_dynamic = True  # Default to dynamic
    if args.static_whitelist:
        use_dynamic = False
    elif args.dynamic_whitelist:
        use_dynamic = True
    
    # Initialize generator
    print("Initializing AI Alpha Generation System...")
    if use_dynamic:
        print("  - Attempting to use dynamic operator whitelist from WorldQuant BRAIN")
    else:
        print("  - Using static operator whitelist")
    
    generator = AlphaGenerationSystem(use_dynamic_whitelist=use_dynamic)
    
    if args.verbose:
        print(f"Available dataset fields for {args.region}: {len(generator.dataset_fields.get(args.region, []))}")
        print(f"Financial concepts available: {list(generator.financial_concepts.keys())}")
    
    # Filter concepts if specified
    if args.concepts:
        requested_concepts = [c.strip() for c in args.concepts.split(',')]
        valid_concepts = list(generator.financial_concepts.keys())
        invalid_concepts = [c for c in requested_concepts if c not in valid_concepts]
        
        if invalid_concepts:
            print(f"Warning: Invalid concepts ignored: {invalid_concepts}")
        
        # Override the generator's concepts (this would require modifying the class)
        # For now, just validate the input
        for concept in requested_concepts:
            if concept not in valid_concepts:
                print(f"Available concepts: {valid_concepts}")
                sys.exit(1)
    
    # Generate strategies
    if args.worldquant:
        print(f"\nGenerating {args.num_strategies} strategies using WorldQuant FAST EXPRESSION format...")
        print(f"Region: {args.region}")
        
        try:
            strategies = generator.generate_worldquant_alphas(
                n_strategies=args.num_strategies,
                region=args.region
            )
            
            print(f"✓ Successfully generated {len(strategies)} WorldQuant format strategies")
            
        except Exception as e:
            print(f"Error during WorldQuant generation: {e}")
            if args.verbose:
                import traceback
                traceback.print_exc()
            sys.exit(1)
    else:
        print(f"\nGenerating {args.num_strategies} strategies using traditional method...")
        print(f"Region: {args.region}")
        print(f"Hybridization rate: {args.hybridization:.1%}")
        
        try:
            strategies = generator.generate_alphas(
                n_strategies=args.num_strategies,
                region=args.region,
                hybridization_rate=args.hybridization
            )
            
            print(f"✓ Successfully generated {len(strategies)} strategies")
            
        except Exception as e:
            print(f"Error during generation: {e}")
            if args.verbose:
                import traceback
                traceback.print_exc()
            sys.exit(1)
    
    # Save to main output file
    if args.output:
        output_path = args.output
    else:
        timestamp = int(time.time())
        output_path = f"ai_generated_alphas_{timestamp}.json"
    
    try:
        saved_path = generator.save_strategies_to_file(strategies, args.output)
        print(f"✓ Strategies saved to: {saved_path}")
    except Exception as e:
        print(f"Error saving strategies: {e}")
        sys.exit(1)
    
    # Export to additional formats
    if args.export_csv:
        try:
            export_to_csv(strategies, args.export_csv)
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
    
    if args.export_sim:
        try:
            export_for_simulation(strategies, args.export_sim)
        except Exception as e:
            print(f"Error exporting for simulation: {e}")
    
    # Display results
    if not args.summary_only:
        print_strategy_summary(strategies)
    
    if args.detailed:
        print_detailed_strategies(strategies, args.show_invalid)
    elif not args.summary_only:
        # Show abbreviated listing
        valid_count = 0
        print(f"\n{'='*60}")
        print(f"GENERATED STRATEGIES (Valid Only)")
        print(f"{'='*60}")
        
        for i, strategy in enumerate(strategies, 1):
            if strategy["metadata"]["validation"]["syntax_ok"]:
                valid_count += 1
                print(f"\n[{i:02d}] {strategy['natural_spec']}")
                print(f"     {strategy['fast_expression']}")
                print(f"     Type: {strategy['generation_info']['type']} | "
                      f"Behavior: {strategy['metadata']['expected_behavior']}")
        
        if valid_count == 0:
            print("No valid strategies generated!")
    
    print(f"\n🎯 Generation complete! Check output files for detailed results.")

if __name__ == "__main__":
    import time
    main()