"""
Demo script for the AlphaGen Engine

This script demonstrates how to use the AlphaGen engine to generate, analyze, 
and improve alpha expressions with detailed performance evaluation.
"""

import sys
import json
from pathlib import Path

# Add src to path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from alpha_generator.engines.alphagen_engine import run_alphagen_analysis
from alpha_generator.workflows.alphagen_workflow import run_alphagen_workflow

def demo_alphagen_engine():
    """Demonstrate the AlphaGen engine capabilities."""
    
    print("=" * 80)
    print("ALPHAGEN ENGINE DEMONSTRATION")
    print("=" * 80)
    print("This demo showcases the AlphaGen approach for alpha generation and improvement:")
    print("1. Generate valid BRAIN syntax alpha expressions")
    print("2. Analyze simulation results with detailed performance evaluation")
    print("3. Identify weaknesses and propose improvements")
    print("4. Generate enhanced alpha expressions")
    print("5. Propose new features for pipeline enhancement")
    print()
    
    try:
        print("1. SINGLE ALPHA ANALYSIS AND IMPROVEMENT")
        print("-" * 50)
        
        # Example alpha to improve
        previous_alpha = "rank(ts_mean(close, 20) - ts_mean(close, 60))"
        print(f"Previous Alpha: {previous_alpha}")
        
        # Mock simulation results (in practice, these would come from actual simulation)
        simulation_results = {
            "sharpe_ratio": 1.1,
            "fitness": 0.8,
            "turnover": 75.0,
            "alpha_quality_factor": 1.2,
            "turnover_stability": 0.85,
            "sub_universe_robustness": 0.78,
            "sharpe_2020": 0.9,
            "sharpe_2021": 1.2,
            "sharpe_2022": 1.0,
            "sharpe_2023": 1.3,
            "sharpe_2024": 0.8
        }
        
        print("\\nSimulation Results:")
        for key, value in simulation_results.items():
            print(f"  {key}: {value}")
        
        # Run AlphaGen analysis
        print("\\nRunning AlphaGen analysis...")
        result = run_alphagen_analysis(previous_alpha, simulation_results)
        
        print("\\nANALYSIS RESULTS:")
        print(f"Improved Alpha Expression: {result['Alpha Expression']}")
        print(f"Hypothesis: {result['Hypothesis']}")
        print(f"Iteration Changes: {result['Iteration Changes']}")
        print(f"New Feature Proposal: {result['New Feature Proposal']}")
        
        print("\\nPerformance Analysis:")
        perf_analysis = result['Performance Analysis']
        print(f"  Sharpe Analysis: {perf_analysis['Sharpe Analysis']}")
        print(f"  Fitness Analysis: {perf_analysis['Fitness Analysis']}")
        print(f"  Turnover Analysis: {perf_analysis['Turnover Analysis']}")
        print(f"  Identified Weaknesses: {', '.join(perf_analysis['Identified Weaknesses'])}")
        
        print("\\n" + "=" * 80)
        print("2. COMPLETE ALPHAGEN WORKFLOW")
        print("-" * 50)
        
        # Run complete workflow
        print("Running complete AlphaGen workflow (3 iterations)...")
        workflow_results = run_alphagen_workflow(
            initial_alpha=previous_alpha,
            max_iterations=3
        )
        
        print("\\nWORKFLOW RESULTS:")
        print(f"Completed {workflow_results['iterations']} iterations")
        print(workflow_results['summary'])
        
        print("\\n" + "=" * 80)
        print("DEMONSTRATION COMPLETE")
        print("=" * 80)
        
    except Exception as e:
        print(f"\\n❌ Error in AlphaGen demo: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = demo_alphagen_engine()
    if success:
        print("\\n✅ AlphaGen demo completed successfully!")
    else:
        print("\\n❌ AlphaGen demo failed!")
        sys.exit(1)