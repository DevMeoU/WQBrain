#!/usr/bin/env python3
"""
Script to validate that datasets are properly structured for alpha generation.
This script checks the datasets_usa.md file to ensure it has the correct format
and contains the necessary information for the alpha generation engine.
"""

import os
import re
from pathlib import Path

def validate_datasets_md(file_path: str) -> dict:
    """
    Validate the datasets markdown file structure and content.
    
    Args:
        file_path: Path to the datasets_usa.md file
        
    Returns:
        Dictionary with validation results
    """
    results = {
        'file_exists': False,
        'valid_format': False,
        'field_count': 0,
        'categories_found': [],
        'errors': [],
        'warnings': []
    }
    
    # Check if file exists
    if not os.path.exists(file_path):
        results['errors'].append(f"File not found: {file_path}")
        return results
    
    results['file_exists'] = True
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for basic structure
        if not content.startswith('# WorldQuant BRAIN Datasets - USA Region'):
            results['warnings'].append("File doesn't start with expected header")
        
        # Count fields by looking for table rows
        field_lines = [line for line in content.split('\n') if line.startswith('|') and not line.startswith('| ---')]
        results['field_count'] = max(0, len(field_lines) - 1)  # Subtract header line
        
        # Look for strategy categories
        categories = re.findall(r'## (.+ Strategies)', content)
        results['categories_found'] = categories
        
        # Check for required columns in tables
        required_columns = ['Field', 'Description', 'Type', 'Coverage', 'Users', 'Alphas', 'Dataset']
        header_lines = [line for line in content.split('\n') if line.startswith('|') and 'Field' in line]
        
        if header_lines:
            header = header_lines[0]
            for column in required_columns:
                if column not in header:
                    results['errors'].append(f"Missing required column: {column}")
        
        # Validate basic format
        if len(categories) > 0 or '##' in content:
            results['valid_format'] = True
        else:
            results['warnings'].append("No strategy categories found")
            # Check if it's in the old format
            if '| Field' in content and '| Description' in content:
                results['valid_format'] = True
                results['warnings'].append("File appears to be in old format (no strategy categorization)")
        
        # Check for reasonable field count
        if results['field_count'] < 100:
            results['warnings'].append(f"Unusually low field count: {results['field_count']}")
        elif results['field_count'] > 5000:
            results['warnings'].append(f"Unusually high field count: {results['field_count']}")
            
    except Exception as e:
        results['errors'].append(f"Error reading file: {str(e)}")
    
    return results

def validate_alpha_engine_dataset_integration() -> dict:
    """
    Validate that the alpha generation engine can properly load and use the datasets.
    
    Returns:
        Dictionary with validation results
    """
    results = {
        'engine_import_success': False,
        'dataset_loading_success': False,
        'errors': [],
        'warnings': []
    }
    
    try:
        # Try to import the alpha generation engine
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
        
        from alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine
        results['engine_import_success'] = True
        
        # Try to create an engine instance and load datasets
        engine = AlphaGenerationEngine(use_dynamic_whitelist=False)
        if hasattr(engine, 'dataset_fields') and 'USA' in engine.dataset_fields:
            results['dataset_loading_success'] = len(engine.dataset_fields['USA']) > 0
            if not results['dataset_loading_success']:
                results['warnings'].append("No USA dataset fields loaded")
        else:
            results['errors'].append("dataset_fields attribute not found or USA key missing")
            
    except ImportError as e:
        results['errors'].append(f"Failed to import AlphaGenerationEngine: {str(e)}")
    except Exception as e:
        results['errors'].append(f"Error during engine validation: {str(e)}")
    
    return results

def main():
    """Main function to execute the validation."""
    print("Validating datasets for alpha generation strategy...")
    print("=" * 50)
    
    # Define paths
    project_root = Path(__file__).resolve().parents[2]
    datasets_file = project_root / "reference_documentation" / "datasets_usa.md"
    
    # Validate datasets file
    print("1. Validating datasets_usa.md file structure...")
    file_results = validate_datasets_md(str(datasets_file))
    
    print(f"   File exists: {file_results['file_exists']}")
    print(f"   Valid format: {file_results['valid_format']}")
    print(f"   Field count: {file_results['field_count']}")
    print(f"   Categories found: {len(file_results['categories_found'])}")
    if file_results['categories_found']:
        for cat in file_results['categories_found'][:3]:  # Show first 3
            print(f"     - {cat}")
        if len(file_results['categories_found']) > 3:
            print(f"     ... and {len(file_results['categories_found']) - 3} more")
    
    if file_results['errors']:
        print("   ERRORS:")
        for error in file_results['errors']:
            print(f"     - {error}")
    
    if file_results['warnings']:
        print("   WARNINGS:")
        for warning in file_results['warnings']:
            print(f"     - {warning}")
    
    print()
    
    # Validate alpha engine integration
    print("2. Validating alpha generation engine integration...")
    engine_results = validate_alpha_engine_dataset_integration()
    
    print(f"   Engine import success: {engine_results['engine_import_success']}")
    print(f"   Dataset loading success: {engine_results['dataset_loading_success']}")
    
    if engine_results['errors']:
        print("   ERRORS:")
        for error in engine_results['errors']:
            print(f"     - {error}")
    
    if engine_results['warnings']:
        print("   WARNINGS:")
        for warning in engine_results['warnings']:
            print(f"     - {warning}")
    
    print()
    print("=" * 50)
    
    # Overall assessment
    overall_success = (
        file_results['file_exists'] and 
        file_results['valid_format'] and 
        file_results['field_count'] > 0 and
        not file_results['errors'] and
        engine_results['engine_import_success'] and
        engine_results['dataset_loading_success'] and
        not engine_results['errors']
    )
    
    if overall_success:
        print("✅ ALL VALIDATIONS PASSED")
        print("Datasets are properly structured and integrated with the alpha generation engine.")
    else:
        print("❌ VALIDATION ISSUES FOUND")
        print("Please check the errors and warnings above.")
    
    return overall_success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)