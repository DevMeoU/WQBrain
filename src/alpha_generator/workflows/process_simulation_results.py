"""
Process real simulation results and continue AlphaGen improvement cycle

This module provides functionality to:
1. Process real simulation results from WorldQuant BRAIN
2. Continue the AlphaGen improvement cycle with actual data
3. Track performance improvements over iterations
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add src to path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from alpha_generator.engines.alphagen_engine import run_alphagen_analysis
from alpha_generator.workflows.alphagen_workflow import AlphaGenWorkflow
from alpha_generator.utils.logger import get_logger

logger = get_logger(__name__)

def parse_simulation_results(simulation_output: Dict[str, Any]) -> Dict[str, Any]:
    """
    Parse simulation results from WorldQuant BRAIN format to AlphaGen format.
    
    Args:
        simulation_output: Raw simulation output from WorldQuant BRAIN
        
    Returns:
        Parsed results in AlphaGen format
    """
    # Extract key metrics from simulation output
    parsed_results = {
        "sharpe_ratio": simulation_output.get("sharpe", simulation_output.get("sharpe_ratio", 0)),
        "fitness": simulation_output.get("fitness", 0),
        "turnover": simulation_output.get("turnover", 100),
        "alpha_quality_factor": simulation_output.get("information_coefficient", 0),
        "turnover_stability": simulation_output.get("turnover_stability", 0),
        "sub_universe_robustness": simulation_output.get("sub_universe_robustness", 0)
    }
    
    # Add yearly statistics if available
    yearly_data = simulation_output.get("yearly_stats", {})
    for year, stats in yearly_data.items():
        if "sharpe" in stats:
            parsed_results[f"sharpe_{year}"] = stats["sharpe"]
        if "fitness" in stats:
            parsed_results[f"fitness_{year}"] = stats["fitness"]
    
    return parsed_results

def continue_alphagen_improvement(
    previous_alpha: str,
    simulation_results: Dict[str, Any],
    output_dir: str = None,
    max_additional_iterations: int = 3
) -> Dict[str, Any]:
    """
    Continue AlphaGen improvement using real simulation results.
    
    Args:
        previous_alpha: Alpha expression to improve
        simulation_results: Real simulation results
        output_dir: Directory to save results
        max_additional_iterations: Maximum number of additional iterations
        
    Returns:
        Improvement results
    """
    logger.info("Continuing AlphaGen improvement with real simulation results")
    
    # Parse simulation results to AlphaGen format
    parsed_results = parse_simulation_results(simulation_results)
    
    # Initialize AlphaGen workflow
    workflow = AlphaGenWorkflow(output_dir)
    
    # Run additional iterations
    current_alpha = previous_alpha
    current_results = parsed_results
    
    improvement_results = {
        "initial_alpha": previous_alpha,
        "initial_performance": parsed_results,
        "iterations": []
    }
    
    for i in range(1, max_additional_iterations + 1):
        logger.info(f"Running AlphaGen improvement iteration {i}")
        
        try:
            # Run AlphaGen analysis with real results
            iteration_result = run_alphagen_analysis(current_alpha, current_results)
            
            # Save iteration results
            workflow._save_iteration_results(iteration_result, i)
            
            # Track improvement
            iteration_data = {
                "iteration": i,
                "alpha_expression": iteration_result["Alpha Expression"],
                "changes": iteration_result["Iteration Changes"],
                "performance_analysis": iteration_result["Performance Analysis"],
                "new_feature_proposal": iteration_result["New Feature Proposal"]
            }
            improvement_results["iterations"].append(iteration_data)
            
            # Update for next iteration
            current_alpha = iteration_result["Alpha Expression"]
            # In a real implementation, you would get new simulation results here
            # For now, we'll mock improved results
            current_results = workflow._mock_improved_simulation_results(current_results, i)
            
        except Exception as e:
            logger.error(f"Error in AlphaGen improvement iteration {i}: {e}")
            break
    
    # Generate final summary
    summary = workflow._generate_process_summary([{ "Alpha Expression": current_alpha }])  # Simplified
    improvement_results["final_alpha"] = current_alpha
    improvement_results["summary"] = summary
    
    # Save complete results
    if output_dir:
        complete_file = Path(output_dir) / "continuation_results.json"
        with open(complete_file, 'w', encoding='utf-8') as f:
            json.dump(improvement_results, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved continuation results to {complete_file}")
    
    return improvement_results

def analyze_alpha_performance(alpha_expression: str, simulation_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze alpha performance using AlphaGen engine.
    
    Args:
        alpha_expression: Alpha expression to analyze
        simulation_results: Real simulation results
        
    Returns:
        Performance analysis
    """
    # Parse simulation results
    parsed_results = parse_simulation_results(simulation_results)
    
    # Create AlphaGen engine for analysis
    from alpha_generator.engines.alphagen_engine import AlphaGenEngine
    engine = AlphaGenEngine()
    
    # Analyze performance
    analysis = engine.analyze_simulation_results(parsed_results)
    
    # Add alpha expression to analysis
    analysis["alpha_expression"] = alpha_expression
    
    return analysis

def main():
    """Main entry point for processing simulation results."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Process simulation results and continue AlphaGen improvement")
    parser.add_argument("--alpha-file", type=str, help="File containing alpha expression")
    parser.add_argument("--results-file", type=str, help="File containing simulation results")
    parser.add_argument("--output-dir", type=str, help="Directory to save results")
    parser.add_argument("--iterations", type=int, default=3, help="Number of additional iterations")
    
    args = parser.parse_args()
    
    try:
        # Load alpha expression
        if args.alpha_file:
            with open(args.alpha_file, 'r', encoding='utf-8') as f:
                if args.alpha_file.endswith('.json'):
                    alpha_data = json.load(f)
                    alpha_expression = alpha_data.get("Alpha Expression", alpha_data.get("expression", ""))
                else:
                    alpha_expression = f.read().strip()
        else:
            # Use the final alpha from our previous run
            alpha_expression = "ts_rank(ts_decay_linear(rank(ts_decay_linear(rank(ts_decay_linear(rank(ts_decay_linear(ts_zscore(high, 22), 20) + ts_delta(close, 5)), 20) + ts_delta(close, 5)), 20) + ts_delta(close, 5)), 20), 10)"
        
        # Load simulation results
        if args.results_file:
            with open(args.results_file, 'r', encoding='utf-8') as f:
                simulation_results = json.load(f)
        else:
            # Use mock results for demonstration
            simulation_results = {
                "sharpe": 1.8,
                "fitness": 1.2,
                "turnover": 65.0,
                "information_coefficient": 0.08,
                "turnover_stability": 0.85,
                "sub_universe_robustness": 0.78,
                "yearly_stats": {
                    "2020": {"sharpe": 1.5, "fitness": 1.3},
                    "2021": {"sharpe": 2.1, "fitness": 1.5},
                    "2022": {"sharpe": 1.2, "fitness": 1.0},
                    "2023": {"sharpe": 1.9, "fitness": 1.4},
                    "2024": {"sharpe": 1.6, "fitness": 1.1}
                }
            }
        
        # Analyze current performance
        print("ANALYZING CURRENT ALPHA PERFORMANCE")
        print("=" * 50)
        performance_analysis = analyze_alpha_performance(alpha_expression, simulation_results)
        print(f"Alpha Expression: {alpha_expression}")
        print(f"Sharpe Analysis: {performance_analysis['sharpe_analysis']}")
        print(f"Fitness Analysis: {performance_analysis['fitness_analysis']}")
        print(f"Turnover Analysis: {performance_analysis['turnover_analysis']}")
        print(f"Identified Weaknesses: {', '.join(performance_analysis['weaknesses'])}")
        
        # Continue improvement
        print("\nCONTINUING ALPHAGEN IMPROVEMENT")
        print("=" * 50)
        improvement_results = continue_alphagen_improvement(
            alpha_expression, 
            simulation_results, 
            args.output_dir, 
            args.iterations
        )
        
        # Print summary
        print(f"\nFinal Improved Alpha: {improvement_results['final_alpha']}")
        print(f"Improvement Summary: {improvement_results['summary']}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Error processing simulation results: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())