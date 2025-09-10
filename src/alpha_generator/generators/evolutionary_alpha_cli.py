#!/usr/bin/env python3
"""
CLI for Evolutionary Alpha Generation System

This script provides a command-line interface for generating alpha strategies
using the evolutionary approach with 3 generations.
"""

import sys
import json
import argparse
from pathlib import Path
from typing import List, Dict, Any

# Add src to path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from alpha_generator.engines.evolutionary_alpha_generator import EvolutionaryAlphaGenerator

def load_base_alphas(file_path: str) -> List[Dict[str, Any]]:
    """
    Load base alphas from a JSON file.
    
    Args:
        file_path: Path to the JSON file containing base alphas
        
    Returns:
        List of alpha dictionaries
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            elif isinstance(data, dict) and 'alphas' in data:
                return data['alphas']
            else:
                raise ValueError("Invalid file format")
    except Exception as e:
        print(f"Error loading base alphas: {e}")
        return []

def save_alphas(alphas: List[Dict[str, Any]], file_path: str):
    """
    Save alphas to a JSON file.
    
    Args:
        alphas: List of alpha dictionaries
        file_path: Path to save the JSON file
    """
    try:
        # Ensure the directory exists
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(alphas, f, indent=2, ensure_ascii=False)
        print(f"Alphas saved to {file_path}")
    except Exception as e:
        print(f"Error saving alphas: {e}")

def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Evolutionary Alpha Generation System for WorldQuant BRAIN",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate Generation 1 alphas
  python evolutionary_alpha_cli.py --generation 1
  
  # Generate Generation 2 alphas from previous results
  python evolutionary_alpha_cli.py --generation 2 --base-alphas gen1_results.json
  
  # Generate Generation 3 alphas from previous results
  python evolutionary_alpha_cli.py --generation 3 --base-alphas gen2_results.json
  
  # Save results to a specific file
  python evolutionary_alpha_cli.py --generation 1 --output gen1_results.json
        """
    )
    
    parser.add_argument(
        '--generation',
        type=int,
        choices=[1, 2, 3],
        default=1,
        help='Generation number (1, 2, or 3)'
    )
    
    parser.add_argument(
        '--base-alphas',
        type=str,
        help='Path to JSON file containing base alphas for generations 2 and 3'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        help='Path to save results (default: prints to stdout)'
    )
    
    parser.add_argument(
        '--format',
        choices=['json', 'text'],
        default='text',
        help='Output format (default: text)'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.generation > 1 and not args.base_alphas:
        print(f"Error: --base-alphas is required for generation {args.generation}")
        return 1
    
    # Load base alphas if needed
    base_alphas = None
    if args.base_alphas:
        base_alphas = load_base_alphas(args.base_alphas)
        if not base_alphas:
            print(f"Error: Could not load base alphas from {args.base_alphas}")
            return 1
    
    # Generate alphas
    try:
        generator = EvolutionaryAlphaGenerator()
        alphas = generator.generate_evolutionary_alphas(base_alphas, args.generation)
        
        # Output results
        if args.format == 'json':
            if args.output:
                save_alphas(alphas, args.output)
            else:
                print(json.dumps(alphas, indent=2, ensure_ascii=False))
        else:  # text format
            output = generator.format_output(alphas)
            if args.output:
                try:
                    with open(args.output, 'w', encoding='utf-8') as f:
                        f.write(output)
                    print(f"Results saved to {args.output}")
                except Exception as e:
                    print(f"Error saving results: {e}")
            else:
                print(output)
                
    except Exception as e:
        print(f"Error generating alphas: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())