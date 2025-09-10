import json
import os
from pathlib import Path
from typing import List, Dict, Any

# Standardized path setup
import sys
from pathlib import Path
project_root = Path(__file__).parents[3]
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from alpha_generator.utils.logger import get_logger

logger = get_logger(__name__)

def consolidate_alphas():
    """
    Consolidate all individual alpha files into a single alphas.jsonl file
    for simulation submission.
    """
    
    # Set up directories
    project_root = Path(__file__).parents[3]
    alphas_dir = project_root / "data" / "processed" / "alphas"
    output_file = alphas_dir / "alphas.jsonl"
    
    if not alphas_dir.exists():
        logger.error(f"Alphas directory not found: {alphas_dir}")
        return False
    
    # Find all alpha files with valid code
    alpha_files = list(alphas_dir.glob("*.alphas.json"))
    
    if not alpha_files:
        logger.warning("No alpha files found to consolidate")
        return False
    
    logger.info(f"Found {len(alpha_files)} alpha files to consolidate")
    
    consolidated_alphas = []
    processed_count = 0
    error_count = 0
    
    for alpha_file in alpha_files:
        try:
            with open(alpha_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Handle both single alpha and list of alphas
            if isinstance(data, list):
                alphas = data
            else:
                alphas = [data]
            
            for alpha in alphas:
                # Validate required fields
                if not isinstance(alpha, dict):
                    continue
                
                # Check for essential fields
                code = alpha.get('code', '').strip()
                if not code:
                    logger.debug(f"Skipping alpha without code in {alpha_file.name}")
                    continue
                
                # Ensure required fields are present
                alpha_entry = {
                    'code': code,
                    'region': alpha.get('region', 'USA'),
                    'neutralizations': alpha.get('neutralizations', ['sector', 'market']),
                    'alpha_id': alpha.get('alpha_id', alpha_file.stem),
                    'description': alpha.get('description', f"Alpha from {alpha_file.stem}"),
                    'source_file': alpha_file.name
                }
                
                # Add any additional metadata
                for key in ['expected_behavior', 'complexity_score', 'datasets_used']:
                    if key in alpha:
                        alpha_entry[key] = alpha[key]
                
                consolidated_alphas.append(alpha_entry)
                processed_count += 1
                
        except Exception as e:
            logger.error(f"Error processing {alpha_file.name}: {e}")
            error_count += 1
            continue
    
    if not consolidated_alphas:
        logger.warning("No valid alphas found to consolidate")
        return False
    
    # Write consolidated file in JSONL format
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            for alpha in consolidated_alphas:
                f.write(json.dumps(alpha, ensure_ascii=False) + '\n')
        
        logger.info(f"Successfully consolidated {processed_count} alphas into {output_file}")
        logger.info(f"Processed files: {len(alpha_files)}, Errors: {error_count}")
        
        # Show sample of what was created
        if consolidated_alphas:
            sample = consolidated_alphas[0]
            logger.info(f"Sample alpha: {sample.get('alpha_id')} - {sample.get('code', '')[:50]}...")
        
        return True
        
    except Exception as e:
        logger.error(f"Error writing consolidated file: {e}")
        return False

def consolidate_ai_generated_alphas():
    """
    Also consolidate any AI-generated alphas from the AI alpha generation system.
    """
    
    # Define project root
    project_root = Path(__file__).parents[3]
    
    # Look for AI-generated alpha files
    ai_alpha_files = list(project_root.glob("src/alpha_generator/generated_alphas_*.json"))
    
    if not ai_alpha_files:
        logger.info("No AI-generated alpha files found")
        return []
    
    logger.info(f"Found {len(ai_alpha_files)} AI-generated alpha files")
    
    ai_alphas = []
    
    for ai_file in ai_alpha_files:
        try:
            with open(ai_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, list):
                for alpha in data:
                    if alpha.get('metadata', {}).get('validation', {}).get('syntax_ok', False):
                        ai_alpha_entry = {
                            'code': alpha.get('fast_expression', ''),
                            'region': alpha.get('metadata', {}).get('region', 'USA'),
                            'neutralizations': ['sector', 'market'],
                            'alpha_id': alpha.get('alpha_id', f"ai_{len(ai_alphas)}"),
                            'description': alpha.get('natural_spec', 'AI-generated alpha'),
                            'source_file': ai_file.name,
                            'generation_type': 'AI-generated',
                            'expected_behavior': alpha.get('metadata', {}).get('expected_behavior', ''),
                            'generation_info': alpha.get('generation_info', {})
                        }
                        ai_alphas.append(ai_alpha_entry)
                        
        except Exception as e:
            logger.error(f"Error processing AI alpha file {ai_file.name}: {e}")
            continue
    
    logger.info(f"Consolidated {len(ai_alphas)} AI-generated alphas")
    return ai_alphas

def main():
    """Main consolidation function."""
    
    # Define project root
    project_root = Path(__file__).parents[3]
    
    logger.info("Starting alpha consolidation process...")
    
    # Consolidate traditional alphas
    success = consolidate_alphas()
    
    # Also consolidate AI-generated alphas if any exist
    ai_alphas = consolidate_ai_generated_alphas()
    
    if ai_alphas:
        # Append AI alphas to the consolidated file
        alphas_dir = project_root / "data" / "processed" / "alphas"
        output_file = alphas_dir / "alphas.jsonl"
        
        try:
            with open(output_file, 'a', encoding='utf-8') as f:
                for alpha in ai_alphas:
                    f.write(json.dumps(alpha, ensure_ascii=False) + '\n')
            
            logger.info(f"Added {len(ai_alphas)} AI-generated alphas to consolidated file")
            
        except Exception as e:
            logger.error(f"Error appending AI alphas: {e}")
    
    if success or ai_alphas:
        logger.info("✅ Alpha consolidation completed successfully!")
        logger.info("You can now run the simulation sender to submit alphas.")
        return True
    else:
        logger.error("❌ Alpha consolidation failed!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)