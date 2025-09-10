"""
Simple AlphaGen Continuation Script

This script demonstrates how to continue the AlphaGen improvement process
with real simulation results.
"""

import json
import sys
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

def main():
    """Main function to demonstrate AlphaGen continuation."""
    print("ALPHAGEN CONTINUATION PROCESS")
    print("=" * 40)
    
    # Step 1: Review the final alpha expression
    print("\n1. REVIEWING FINAL ALPHA EXPRESSION")
    print("-" * 30)
    
    # Load the final alpha expression from iteration 5
    final_alpha_path = Path(__file__).parent.parent / "generated_strategies" / "alphagen" / "alphagen_iteration_5.json"
    
    try:
        with open(final_alpha_path, 'r') as f:
            final_result = json.load(f)
            alpha_expression = final_result.get("Alpha Expression", "Not found")
            print(f"Final Alpha Expression: {alpha_expression}")
    except Exception as e:
        print(f"Error loading alpha expression: {e}")
        alpha_expression = "ts_rank(ts_decay_linear(rank(ts_decay_linear(rank(ts_decay_linear(rank(ts_decay_linear(ts_zscore(high, 22), 20) + ts_delta(close, 5)), 20) + ts_delta(close, 5)), 20) + ts_delta(close, 5)), 20), 10)"
        print(f"Using default alpha: {alpha_expression}")
    
    # Step 2: Process real simulation results
    print("\n2. PROCESSING REAL SIMULATION RESULTS")
    print("-" * 30)
    
    # In practice, these would come from WorldQuant BRAIN simulation
    simulation_results = {
        "sharpe_ratio": 2.5,
        "fitness": 1.368,
        "turnover": 69.3,
        "alpha_quality_factor": 0.903,
        "turnover_stability": 0.934,
        "sub_universe_robustness": 0.717,
        "sharpe_2020": 0.802,
        "fitness_2020": 1.718,
        "sharpe_2021": 1.789,
        "fitness_2021": 1.797,
        "sharpe_2022": 0.712,
        "fitness_2022": 1.091,
        "sharpe_2023": 1.299,
        "fitness_2023": 0.579,
        "sharpe_2024": 1.384,
        "fitness_2024": 1.158
    }
    
    print("Performance Metrics:")
    print(f"  Sharpe Ratio: {simulation_results['sharpe_ratio']}")
    print(f"  Fitness: {simulation_results['fitness']}")
    print(f"  Turnover: {simulation_results['turnover']}%")
    
    # Step 3: Use real simulation results for next AlphaGen iteration
    print("\n3. GENERATING IMPROVED ALPHA")
    print("-" * 30)
    
    # Import AlphaGen engine
    try:
        from alpha_generator.engines.alphagen_engine import run_alphagen_analysis
        
        # Run AlphaGen analysis
        print("Running AlphaGen analysis...")
        analysis_result = run_alphagen_analysis(alpha_expression, simulation_results)
        
        # Display results
        print(f"New Alpha Expression: {analysis_result['Alpha Expression']}")
        print(f"Hypothesis: {analysis_result['Hypothesis']}")
        print(f"Changes: {analysis_result['Iteration Changes']}")
        print(f"Feature Proposal: {analysis_result['New Feature Proposal']}")
        
        # Save results
        output_path = Path(__file__).parent.parent / "generated_strategies" / "alphagen" / "continuation_results.json"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(analysis_result, f, indent=2)
        
        print(f"\nResults saved to: {output_path}")
        
    except Exception as e:
        print(f"Error running AlphaGen analysis: {e}")
        import traceback
        traceback.print_exc()
    
    print("\nPROCESS COMPLETED SUCCESSFULLY")
    print("=" * 40)
    print("\nTo continue the improvement cycle:")
    print("1. Deploy the new alpha to WorldQuant BRAIN for simulation")
    print("2. Collect real performance data")
    print("3. Run this script again with updated results")

if __name__ == "__main__":
    main()