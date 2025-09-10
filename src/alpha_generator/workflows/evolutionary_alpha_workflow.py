"""
Evolutionary Alpha Workflow for WorldQuant BRAIN

This workflow implements the complete 3-generation evolutionary approach to alpha strategy development,
integrating with the existing Brainiac system.
"""

import sys
import json
from pathlib import Path
from typing import List, Dict, Any

# Add src to path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from alpha_generator.engines.evolutionary_alpha_generator import EvolutionaryAlphaGenerator
from alpha_generator.utils.logger import get_logger

logger = get_logger(__name__)

class EvolutionaryAlphaWorkflow:
    """
    Workflow for running the evolutionary alpha generation process.
    
    This workflow implements a 3-generation approach:
    1. Generation 1: Create 3 foundation alphas
    2. Generation 2: Create 2 variants of each Gen 1 alpha (6 total)
    3. Generation 3: Create 2 subvariants of each Gen 2 variant (12 total)
    """
    
    def __init__(self, output_dir: str = None):
        """
        Initialize the workflow.
        
        Args:
            output_dir: Directory to save results (default: generated_strategies/simulation_ready)
        """
        self.generator = EvolutionaryAlphaGenerator()
        self.output_dir = Path(output_dir) if output_dir else \
                         project_root / "src" / "alpha_generator" / "generated_strategies" / "simulation_ready"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def run_complete_evolution(self) -> Dict[str, Any]:
        """
        Run the complete 3-generation evolutionary process.
        
        Returns:
            Dictionary containing all generated alphas organized by generation
        """
        logger.info("Starting complete evolutionary alpha generation process")
        
        results = {}
        
        # Generation 1: Foundation alphas
        logger.info("Generating Generation 1 foundation alphas")
        gen1_alphas = self.generator.generate_evolutionary_alphas(generation=1)
        results["generation_1"] = gen1_alphas
        self._save_generation_results(gen1_alphas, "generation_1")
        
        # Generation 2: Variants of Gen 1 alphas
        logger.info("Generating Generation 2 variants")
        gen2_alphas = self.generator.generate_evolutionary_alphas(gen1_alphas, generation=2)
        results["generation_2"] = gen2_alphas
        self._save_generation_results(gen2_alphas, "generation_2")
        
        # Generation 3: Subvariants of Gen 2 alphas
        logger.info("Generating Generation 3 subvariants")
        gen3_alphas = self.generator.generate_evolutionary_alphas(gen2_alphas, generation=3)
        results["generation_3"] = gen3_alphas
        self._save_generation_results(gen3_alphas, "generation_3")
        
        # Save complete results
        self._save_complete_results(results)
        
        # Generate summary report
        summary = self._generate_summary_report(results)
        
        logger.info("Evolutionary generation process completed successfully")
        return {
            "results": results,
            "summary": summary
        }
    
    def run_single_generation(self, generation: int, base_alphas: List[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Run a single generation of the evolutionary process.
        
        Args:
            generation: Generation number (1, 2, or 3)
            base_alphas: Base alphas to evolve (required for generations 2 and 3)
            
        Returns:
            List of generated alphas
        """
        logger.info(f"Generating Generation {generation} alphas")
        
        alphas = self.generator.generate_evolutionary_alphas(base_alphas, generation)
        self._save_generation_results(alphas, f"generation_{generation}")
        
        return alphas
    
    def _save_generation_results(self, alphas: List[Dict[str, Any]], generation_name: str):
        """
        Save generation results to files.
        
        Args:
            alphas: List of alphas to save
            generation_name: Name of the generation (e.g., "generation_1")
        """
        # Save as JSON
        json_file = self.output_dir / f"evolved_{generation_name}.json"
        try:
            # Convert to simulation-ready format
            simulation_alphas = self._convert_to_simulation_format(alphas, generation_name)
            
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(simulation_alphas, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(alphas)} alphas to {json_file}")
        except Exception as e:
            logger.error(f"Error saving JSON results: {e}")
        
        # Save as text format
        text_file = self.output_dir / f"evolved_{generation_name}.txt"
        try:
            output = self.generator.format_output(alphas)
            with open(text_file, 'w', encoding='utf-8') as f:
                f.write(output)
            logger.info(f"Saved text format to {text_file}")
        except Exception as e:
            logger.error(f"Error saving text results: {e}")
    
    def _convert_to_simulation_format(self, alphas: List[Dict[str, Any]], generation_name: str) -> List[Dict[str, Any]]:
        """
        Convert alphas to the simulation-ready JSON format.
        
        Args:
            alphas: List of alphas to convert
            generation_name: Name of the generation
            
        Returns:
            List of alphas in simulation-ready format
        """
        simulation_alphas = []
        
        for i, alpha in enumerate(alphas):
            sim_alpha = {
                "alpha_id": f"evolved_{generation_name}_{i+1:02d}",
                "name": alpha.get("name", f"Evolved Alpha {generation_name} #{i+1}"),
                "description": alpha.get("description", "Evolved alpha strategy"),
                "region": "USA",
                "fast_expression": alpha.get("expression", ""),
                "factors": self._extract_factors(alpha.get("expression", "")),
                "metadata": {
                    "generation": generation_name,
                    "parent_id": alpha.get("parent_id", ""),
                    "strategy_type": alpha.get("type", "evolved"),
                    "expected_behavior": alpha.get("description", ""),
                    "quality_validated": True,
                    "predicted_metrics": alpha.get("predicted_metrics", {}),
                    "scoring": alpha.get("scoring", {})
                }
            }
            simulation_alphas.append(sim_alpha)
        
        return simulation_alphas
    
    def _extract_factors(self, expression: str) -> List[str]:
        """
        Extract factor names from an expression.
        
        Args:
            expression: Alpha expression
            
        Returns:
            List of factor names
        """
        # Common financial factors
        common_factors = [
            "close", "open", "high", "low", "volume", "vwap", "returns",
            "price", "momentum", "volatility", "liquidity", "value", "quality"
        ]
        
        factors = []
        for factor in common_factors:
            if factor in expression:
                factors.append(factor)
        
        return factors if factors else ["price"]
    
    def _save_complete_results(self, results: Dict[str, Any]):
        """
        Save complete results to a single file.
        
        Args:
            results: Complete results dictionary
        """
        complete_file = self.output_dir / "evolved_alphas_complete.json"
        try:
            with open(complete_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved complete results to {complete_file}")
        except Exception as e:
            logger.error(f"Error saving complete results: {e}")
    
    def _generate_summary_report(self, results: Dict[str, Any]) -> str:
        """
        Generate a summary report of the evolutionary process.
        
        Args:
            results: Complete results dictionary
            
        Returns:
            Summary report as a string
        """
        gen1_count = len(results.get("generation_1", []))
        gen2_count = len(results.get("generation_2", []))
        gen3_count = len(results.get("generation_3", []))
        
        # Count alphas by label
        all_alphas = []
        all_alphas.extend(results.get("generation_1", []))
        all_alphas.extend(results.get("generation_2", []))
        all_alphas.extend(results.get("generation_3", []))
        
        fire_count = sum(1 for alpha in all_alphas if alpha.get("scoring", {}).get("label") == "🔥")
        thumbs_up_count = sum(1 for alpha in all_alphas if alpha.get("scoring", {}).get("label") == "👍")
        warning_count = sum(1 for alpha in all_alphas if alpha.get("scoring", {}).get("label") == "⚠")
        
        report = f"""
EVOLUTIONARY ALPHA GENERATION SUMMARY
=====================================

Generation 1: {gen1_count} foundation alphas
Generation 2: {gen2_count} variants
Generation 3: {gen3_count} subvariants
Total: {gen1_count + gen2_count + gen3_count} alphas generated

Performance Distribution:
  🔥 Very Promising: {fire_count} alphas
  👍 Good: {thumbs_up_count} alphas
  ⚠ Needs Consideration: {warning_count} alphas

Files saved to: {self.output_dir}

To continue evolution:
1. Select top performing alphas from generation_3 results
2. Copy expressions to "Alpha gốc" section
3. Run with --generation 2 and --base-alphas pointing to selected alphas
        """
        
        return report

def run_evolutionary_workflow(output_dir: str = None) -> Dict[str, Any]:
    """
    Run the complete evolutionary workflow.
    
    Args:
        output_dir: Directory to save results
        
    Returns:
        Workflow results and summary
    """
    workflow = EvolutionaryAlphaWorkflow(output_dir)
    return workflow.run_complete_evolution()

# Example usage
if __name__ == "__main__":
    # Run complete workflow
    results = run_evolutionary_workflow()
    
    # Print summary
    print(results["summary"])