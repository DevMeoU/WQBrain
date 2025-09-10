#!/usr/bin/env python3
"""
Run the complete evolutionary alpha generation workflow
"""

import sys
from pathlib import Path

# Add src to path for imports
project_root = Path(__file__).parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from alpha_generator.workflows.evolutionary_alpha_workflow import run_evolutionary_workflow

def main():
    """Main entry point."""
    print("Running Evolutionary Alpha Generation Workflow")
    print("=" * 50)
    
    try:
        # Run the complete workflow
        results = run_evolutionary_workflow()
        
        # Print the summary
        print(results["summary"])
        
        # Optionally save some sample output
        output_dir = project_root / "outputs" / "evolutionary_alphas"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save Generation 1 results
        gen1_file = output_dir / "generation_1_sample.txt"
        with open(gen1_file, 'w', encoding='utf-8') as f:
            f.write("Generation 1 Foundation Alphas\n")
            f.write("=" * 30 + "\n\n")
            for alpha in results["results"]["generation_1"]:
                scoring = alpha.get("scoring", {})
                f.write(f"{alpha.get('expression', '')}\n")
                f.write(f"  {scoring.get('label', '')} Sharpe: {scoring.get('sharpe', 0)}/5, "
                       f"Fitness: {scoring.get('fitness', 0)}/3, "
                       f"Turnover: {scoring.get('turnover', 0)}/3 - "
                       f"{scoring.get('explanation', '')}\n\n")
        
        print(f"\nSample output saved to {gen1_file}")
        
    except Exception as e:
        print(f"Error running workflow: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())