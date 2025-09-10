"""
Command-line interface for the AlphaGen workflow
"""

import sys
import json
import argparse
from pathlib import Path

# Add src to path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from alpha_generator.workflows.alphagen_workflow import run_alphagen_workflow

def main():
    """Main entry point for the AlphaGen CLI."""
    
    parser = argparse.ArgumentParser(description="AlphaGen - Advanced Alpha Generation and Analysis")
    parser.add_argument("--initial-alpha", type=str, help="Initial alpha expression to improve")
    parser.add_argument("--max-iterations", type=int, default=5, help="Maximum number of improvement iterations")
    parser.add_argument("--output-dir", type=str, help="Directory to save results")
    parser.add_argument("--demo", action="store_true", help="Run demo with example alpha")
    
    args = parser.parse_args()
    
    try:
        if args.demo:
            # Run with example alpha
            initial_alpha = "rank(ts_mean(close, 20) - ts_mean(close, 60))"
            print(f"Running AlphaGen demo with initial alpha: {initial_alpha}")
        else:
            initial_alpha = args.initial_alpha
        
        # Run the AlphaGen workflow
        results = run_alphagen_workflow(
            initial_alpha=initial_alpha,
            max_iterations=args.max_iterations,
            output_dir=args.output_dir
        )
        
        # Print summary
        print(results["summary"])
        
        # Save results to a JSON file if output directory is specified
        if args.output_dir:
            output_path = Path(args.output_dir) / "alphagen_results.json"
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            print(f"\\nResults saved to: {output_path}")
        
        return 0
        
    except Exception as e:
        print(f"Error running AlphaGen workflow: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())