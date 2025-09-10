"""
AlphaGen Workflow - Integrated Alpha Generation and Improvement Pipeline

This module implements a complete workflow for generating, analyzing, and improving
alpha expressions using the AlphaGen approach within the Brainiac system.
"""

import json
import time
from pathlib import Path
from typing import List, Dict, Any

from alpha_generator.utils.logger import get_logger
from alpha_generator.engines.alphagen_engine import AlphaGenEngine, run_alphagen_analysis

logger = get_logger(__name__)

class AlphaGenWorkflow:
    """
    Workflow for running the AlphaGen alpha generation and improvement process.
    
    This workflow implements an iterative approach:
    1. Generate initial alpha expressions
    2. Simulate and analyze performance
    3. Identify weaknesses and propose improvements
    4. Generate improved alphas
    5. Repeat for continuous enhancement
    """
    
    def __init__(self, output_dir: str = None):
        """
        Initialize the AlphaGen workflow.
        
        Args:
            output_dir: Directory to save results (default: generated_strategies/alphagen)
        """
        self.engine = AlphaGenEngine()
        self.output_dir = Path(output_dir) if output_dir else \
                         Path(__file__).parent.parent / "generated_strategies" / "alphagen"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def run_alphagen_iteration(
        self, 
        previous_alpha: str = None, 
        simulation_results: Dict[str, Any] = None,
        iteration: int = 1
    ) -> Dict[str, Any]:
        """
        Run a single AlphaGen iteration.
        
        Args:
            previous_alpha: Previous alpha expression to improve
            simulation_results: Previous simulation results for analysis
            iteration: Current iteration number
            
        Returns:
            Results of this iteration
        """
        logger.info(f"Starting AlphaGen iteration {iteration}")
        
        try:
            # Run AlphaGen analysis and generation
            result = run_alphagen_analysis(previous_alpha, simulation_results)
            
            # Save iteration results
            self._save_iteration_results(result, iteration)
            
            logger.info(f"AlphaGen iteration {iteration} completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"AlphaGen iteration {iteration} failed: {e}")
            raise
    
    def run_complete_alphagen_process(
        self, 
        initial_alpha: str = None,
        max_iterations: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Run the complete AlphaGen process for multiple iterations.
        
        Args:
            initial_alpha: Starting alpha expression
            max_iterations: Maximum number of improvement iterations
            
        Returns:
            List of results from each iteration
        """
        logger.info(f"Starting complete AlphaGen process with up to {max_iterations} iterations")
        
        results = []
        current_alpha = initial_alpha
        previous_simulation = None
        
        for i in range(1, max_iterations + 1):
            # Run iteration
            iteration_result = self.run_alphagen_iteration(
                previous_alpha=current_alpha,
                simulation_results=previous_simulation,
                iteration=i
            )
            
            results.append(iteration_result)
            
            # Update for next iteration
            current_alpha = iteration_result["Alpha Expression"]
            
            # In a real implementation, this would come from actual simulation
            # For now, we'll mock improved results
            previous_simulation = self._mock_improved_simulation_results(
                iteration_result.get("Performance Analysis", {}).get("Simulation Results", {}),
                i
            )
            
            # Check for convergence (in a real implementation, this would be based on actual metrics)
            if i > 1 and self._check_convergence(results):
                logger.info(f"AlphaGen process converged after {i} iterations")
                break
        
        # Generate final summary
        summary = self._generate_process_summary(results)
        self._save_complete_results(results, summary)
        
        logger.info("Complete AlphaGen process finished")
        return results
    
    def _mock_improved_simulation_results(
        self, 
        previous_results: Dict[str, Any], 
        iteration: int
    ) -> Dict[str, Any]:
        """
        Mock improved simulation results for the next iteration.
        In a real implementation, this would come from actual simulation.
        
        Args:
            previous_results: Previous simulation results
            iteration: Current iteration number
            
        Returns:
            Mock improved results
        """
        # Simulate gradual improvement
        improvement_factor = min(1.0, iteration * 0.1)
        
        improved_results = previous_results.copy()
        improved_results["sharpe_ratio"] = min(
            2.5, 
            previous_results.get("sharpe_ratio", 1.0) + improvement_factor
        )
        improved_results["fitness"] = min(
            2.0, 
            previous_results.get("fitness", 0.8) + improvement_factor * 0.8
        )
        improved_results["turnover"] = max(
            30.0, 
            previous_results.get("turnover", 80.0) - improvement_factor * 20
        )
        
        return improved_results
    
    def _check_convergence(self, results: List[Dict[str, Any]]) -> bool:
        """
        Check if the AlphaGen process has converged.
        In a real implementation, this would be based on actual performance metrics.
        
        Args:
            results: List of iteration results
            
        Returns:
            True if converged, False otherwise
        """
        if len(results) < 2:
            return False
            
        # Check if recent improvements are minimal
        recent_result = results[-1]
        previous_result = results[-2]
        
        current_sharpe = recent_result.get("Performance Analysis", {}).get("Simulation Results", {}).get("sharpe_ratio", 0)
        previous_sharpe = previous_result.get("Performance Analysis", {}).get("Simulation Results", {}).get("sharpe_ratio", 0)
        
        # Converge if improvement is less than 0.05
        return abs(current_sharpe - previous_sharpe) < 0.05
    
    def _save_iteration_results(self, result: Dict[str, Any], iteration: int):
        """
        Save results from a single iteration.
        
        Args:
            result: Iteration results
            iteration: Iteration number
        """
        # Save as JSON
        json_file = self.output_dir / f"alphagen_iteration_{iteration}.json"
        try:
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved iteration {iteration} results to {json_file}")
        except Exception as e:
            logger.error(f"Error saving iteration {iteration} results: {e}")
    
    def _generate_process_summary(self, results: List[Dict[str, Any]]) -> str:
        """
        Generate a summary of the complete AlphaGen process.
        
        Args:
            results: List of iteration results
            
        Returns:
            Summary report
        """
        if not results:
            return "No results to summarize"
        
        total_iterations = len(results)
        final_result = results[-1]
        
        # Extract key metrics from final result
        perf_analysis = final_result.get("Performance Analysis", {})
        sim_results = perf_analysis.get("Simulation Results", {})
        
        sharpe = sim_results.get("sharpe_ratio", "N/A")
        fitness = sim_results.get("fitness", "N/A")
        turnover = sim_results.get("turnover", "N/A")
        
        summary = f"""
ALPHAGEN PROCESS SUMMARY
========================

Process completed with {total_iterations} iterations

Final Alpha Performance:
  Sharpe Ratio: {sharpe}
  Fitness: {fitness}
  Turnover: {turnover}%

Key Improvements:
{self._extract_key_improvements(results)}

New Feature Proposals:
  • {final_result.get('New Feature Proposal', 'None')}

Files saved to: {self.output_dir}

To continue improvement:
1. Review the final alpha expression
2. Run actual simulations to get real performance data
3. Use real simulation results for the next AlphaGen iteration
        """
        
        return summary
    
    def _extract_key_improvements(self, results: List[Dict[str, Any]]) -> str:
        """
        Extract key improvements across iterations.
        
        Args:
            results: List of iteration results
            
        Returns:
            Formatted string of key improvements
        """
        improvements = []
        for i, result in enumerate(results, 1):
            changes = result.get("Iteration Changes", "No changes recorded")
            if changes:
                improvements.append(f"  Iteration {i}: {changes}")
        
        return "\n".join(improvements) if improvements else "  No significant improvements recorded"
    
    def _save_complete_results(self, results: List[Dict[str, Any]], summary: str):
        """
        Save complete process results.
        
        Args:
            results: List of iteration results
            summary: Process summary
        """
        # Save all results
        complete_file = self.output_dir / "alphagen_complete_results.json"
        try:
            with open(complete_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved complete results to {complete_file}")
        except Exception as e:
            logger.error(f"Error saving complete results: {e}")
        
        # Save summary
        summary_file = self.output_dir / "alphagen_summary.txt"
        try:
            with open(summary_file, 'w', encoding='utf-8') as f:
                f.write(summary)
            logger.info(f"Saved summary to {summary_file}")
        except Exception as e:
            logger.error(f"Error saving summary: {e}")

def run_alphagen_workflow(
    initial_alpha: str = None,
    max_iterations: int = 5,
    output_dir: str = None
) -> Dict[str, Any]:
    """
    Run the complete AlphaGen workflow.
    
    Args:
        initial_alpha: Starting alpha expression
        max_iterations: Maximum number of improvement iterations
        output_dir: Directory to save results
        
    Returns:
        Workflow results and summary
    """
    workflow = AlphaGenWorkflow(output_dir)
    
    try:
        results = workflow.run_complete_alphagen_process(initial_alpha, max_iterations)
        summary = workflow._generate_process_summary(results)
        
        return {
            "results": results,
            "summary": summary,
            "iterations": len(results)
        }
        
    except Exception as e:
        logger.error(f"AlphaGen workflow failed: {e}")
        raise

# Example usage
if __name__ == "__main__":
    # Run complete workflow
    results = run_alphagen_workflow(
        initial_alpha="rank(ts_mean(close, 20) - ts_mean(close, 60))",
        max_iterations=3
    )
    
    # Print summary
    print(results["summary"])