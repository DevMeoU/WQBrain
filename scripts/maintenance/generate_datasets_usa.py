#!/usr/bin/env python3
"""
Automated script to generate datasets_usa.md file from dataset metadata.
This script reads data from the Datasets directory and creates a datasets_usa.md 
file with the same structure and content format as the original.
"""

import json
import os
from typing import Dict, List

def load_field_metadata(file_path: str) -> List[Dict]:
    """Load field metadata from the JSON file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def format_coverage(coverage: float) -> str:
    """Format coverage as percentage."""
    return f"{int(coverage * 100)}%"

def format_type(field_type: str) -> str:
    """Format field type for display."""
    return field_type.title()

def generate_datasets_usa_md(metadata: List[Dict], output_path: str) -> None:
    """Generate the datasets_usa.md file from field metadata."""
    
    # Filter for USA region only
    usa_fields = [field for field in metadata if field.get('region') == 'USA']
    
    # Sort by dataset name, then by field name to maintain consistent ordering
    usa_fields.sort(key=lambda x: (x['dataset']['name'], x['id']))
    
    # Prepare markdown content
    lines = []
    lines.append("")  # Empty line at the beginning to match original format
    
    # Table header
    header = "| Field                           | Description                                                                                                                                                      | Type   | Coverage | Users | Alphas | Dataset                      |"
    separator = "| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------ | -------- | ----- | ------ | ---------------------------- |"
    
    lines.append(header)
    lines.append(separator)
    
    # Process each field
    for field in usa_fields:
        field_name = field['id']
        description = field['description']
        field_type = format_type(field['type'])
        coverage = format_coverage(field['coverage'])
        users = str(field['userCount'])
        alphas = str(field['alphaCount'])
        dataset = field['dataset']['name']
        
        # Ensure field name column width (31 chars max based on original format)
        field_name_padded = field_name.ljust(31)[:31]
        
        # Ensure description column width (132 chars max based on original format)
        description_padded = description.ljust(132)[:132]
        
        # Ensure type column width (6 chars max)
        type_padded = field_type.ljust(6)[:6]
        
        # Ensure coverage column width (8 chars max)
        coverage_padded = coverage.ljust(8)[:8]
        
        # Ensure users column width (5 chars max)
        users_padded = users.ljust(5)[:5]
        
        # Ensure alphas column width (6 chars max)
        alphas_padded = alphas.ljust(6)[:6]
        
        # Ensure dataset column width (28 chars max)
        dataset_padded = dataset.ljust(28)[:28]
        
        line = f"| {field_name_padded} | {description_padded} | {type_padded} | {coverage_padded} | {users_padded} | {alphas_padded} | {dataset_padded} |"
        lines.append(line)
    
    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    
    print(f"Generated {output_path} with {len(usa_fields)} fields")

def main():
    """Main function to execute the script."""
    # Define paths
    workspace_root = os.path.dirname(os.path.abspath(__file__))
    metadata_file = os.path.join(workspace_root, "Datasets", "field_metadata.json")
    output_file = os.path.join(workspace_root, "AlphaGenerator", "utils", "BrainKnowledgebaseSyntax", "datasets_usa.md")
    
    # Verify input file exists
    if not os.path.exists(metadata_file):
        print(f"Error: Metadata file not found at {metadata_file}")
        return
    
    try:
        # Load metadata
        print("Loading field metadata...")
        metadata = load_field_metadata(metadata_file)
        print(f"Loaded {len(metadata)} fields from metadata file")
        
        # Generate the markdown file
        print("Generating datasets_usa.md...")
        generate_datasets_usa_md(metadata, output_file)
        
        print("Script completed successfully!")
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()