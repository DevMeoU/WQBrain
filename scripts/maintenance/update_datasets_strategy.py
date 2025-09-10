#!/usr/bin/env python3
"""
Script to update datasets according to alpha generation strategy requirements.
This script reads data from field_metadata.json and creates an updated datasets_usa.md 
file that aligns with the alpha generation strategy.
"""

import json
import os
from typing import Dict, List
from pathlib import Path

def load_field_metadata(file_path: str) -> List[Dict]:
    """Load field metadata from the JSON file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        # Handle both list and dict formats
        if isinstance(data, dict) and 'results' in data:
            return data['results']
        elif isinstance(data, list):
            return data
        else:
            return []

def format_coverage(coverage: float) -> str:
    """Format coverage as percentage."""
    if isinstance(coverage, str):
        try:
            coverage = float(coverage)
        except ValueError:
            return "N/A"
    return f"{int(coverage * 100)}%"

def format_type(field_type: str) -> str:
    """Format field type for display."""
    if not field_type:
        return "Vector"
    return field_type.title()

def filter_strategy_relevant_fields(fields: List[Dict]) -> List[Dict]:
    """
    Filter fields that are most relevant for alpha generation strategies.
    This prioritizes fields with high user count and alpha count as they are 
    proven to be valuable for strategy development.
    """
    # Filter for USA region
    usa_fields = [field for field in fields if field.get('region', '').upper() == 'USA']
    
    # Add scoring mechanism to prioritize strategy-relevant fields
    scored_fields = []
    for field in usa_fields:
        # Calculate a relevance score based on user count, alpha count, and coverage
        user_count = field.get('userCount', 0)
        alpha_count = field.get('alphaCount', 0)
        coverage = field.get('coverage', 0)
        
        # Convert to numbers if they're strings
        if isinstance(user_count, str):
            try:
                user_count = int(user_count)
            except ValueError:
                user_count = 0
                
        if isinstance(alpha_count, str):
            try:
                alpha_count = int(alpha_count)
            except ValueError:
                alpha_count = 0
                
        if isinstance(coverage, str):
            try:
                coverage = float(coverage)
            except ValueError:
                coverage = 0.0
        
        # Calculate relevance score (weighted combination)
        relevance_score = (
            user_count * 0.4 +      # 40% weight on user count
            alpha_count * 0.5 +     # 50% weight on alpha count
            coverage * 1000 * 0.1   # 10% weight on coverage (normalized)
        )
        
        field['relevance_score'] = relevance_score
        scored_fields.append(field)
    
    # Sort by relevance score (descending)
    scored_fields.sort(key=lambda x: x['relevance_score'], reverse=True)
    
    # Return top fields that are most relevant for strategy development
    return scored_fields

def categorize_fields_by_strategy(fields: List[Dict]) -> Dict[str, List[Dict]]:
    """
    Categorize fields by financial strategy types to make them more accessible
    for alpha generation.
    """
    categories = {
        'momentum': [],
        'mean_reversion': [],
        'volatility': [],
        'liquidity': [],
        'value': [],
        'quality': [],
        'analyst': [],
        'news_sentiment': [],
        'price_volume': [],
        'other': []
    }
    
    for field in fields:
        field_id = field.get('id', '').lower()
        description = field.get('description', '').lower()
        dataset_name = field.get('dataset', {}).get('name', '').lower() if isinstance(field.get('dataset'), dict) else ''
        
        # Categorize based on field ID and description keywords
        if any(keyword in field_id or keyword in description for keyword in 
               ['return', 'momentum', 'trend', 'slope', 'growth']):
            categories['momentum'].append(field)
        elif any(keyword in field_id or keyword in description for keyword in 
                 ['reversion', 'mean', 'average', 'ma', 'sma', 'ema']):
            categories['mean_reversion'].append(field)
        elif any(keyword in field_id or keyword in description for keyword in 
                 ['volatility', 'std', 'variance', 'risk', 'sigma']):
            categories['volatility'].append(field)
        elif any(keyword in field_id or keyword in description for keyword in 
                 ['volume', 'liquidity', 'turnover', 'flow']):
            categories['liquidity'].append(field)
        elif any(keyword in field_id or keyword in description for keyword in 
                 ['value', 'ratio', 'pe', 'pb', 'price', 'book', 'earnings']):
            categories['value'].append(field)
        elif any(keyword in field_id or keyword in description for keyword in 
                 ['quality', 'roa', 'roe', 'margin', 'profit', 'debt']):
            categories['quality'].append(field)
        elif any(keyword in field_id or keyword in description for keyword in 
                 ['analyst', 'estimate', 'forecast', 'rating']):
            categories['analyst'].append(field)
        elif any(keyword in field_id or keyword in description for keyword in 
                 ['news', 'sentiment', 'score', 'positive', 'negative']):
            categories['news_sentiment'].append(field)
        elif any(keyword in field_id or keyword in description for keyword in 
                 ['price', 'volume', 'close', 'open', 'high', 'low', 'pv']):
            categories['price_volume'].append(field)
        else:
            categories['other'].append(field)
    
    return categories

def generate_datasets_usa_md(metadata: List[Dict], output_path: str, categorized: bool = False) -> None:
    """Generate the datasets_usa.md file from field metadata, optionally with strategy categorization."""
    
    # Filter for USA region only and prioritize strategy-relevant fields
    usa_fields = filter_strategy_relevant_fields(metadata)
    
    # Categorize fields by strategy if requested
    if categorized:
        categorized_fields = categorize_fields_by_strategy(usa_fields)
    else:
        # Sort by dataset name, then by field name to maintain consistent ordering
        usa_fields.sort(key=lambda x: (x.get('dataset', {}).get('name', '') if isinstance(x.get('dataset'), dict) else '', x['id']))
        categorized_fields = {'all': usa_fields}
    
    # Prepare markdown content
    lines = []
    lines.append("# WorldQuant BRAIN Datasets - USA Region")
    lines.append("")
    
    if categorized:
        lines.append("This document organizes datasets by financial strategy types to help with alpha generation.")
        lines.append("")
    
    # Process each category or all fields
    for category, fields in categorized_fields.items():
        if not fields:
            continue
            
        if categorized:
            # Add category header
            category_titles = {
                'momentum': 'Momentum Strategies',
                'mean_reversion': 'Mean Reversion Strategies', 
                'volatility': 'Volatility Strategies',
                'liquidity': 'Liquidity Strategies',
                'value': 'Value Strategies',
                'quality': 'Quality Strategies',
                'analyst': 'Analyst Estimate Strategies',
                'news_sentiment': 'News & Sentiment Strategies',
                'price_volume': 'Price & Volume Strategies',
                'other': 'Other Strategies'
            }
            lines.append(f"## {category_titles.get(category, category.title())}")
            lines.append("")
        
        # Table header
        header = "| Field                           | Description                                                                                                                                                      | Type   | Coverage | Users | Alphas | Dataset                      |"
        separator = "| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------ | -------- | ----- | ------ | ---------------------------- |"
        
        lines.append(header)
        lines.append(separator)
        
        # Process each field (limit to top 100 per category for readability)
        for field in fields[:100]:
            field_name = field['id']
            description = field['description']
            field_type = format_type(field.get('type', 'Vector'))
            coverage = format_coverage(field.get('coverage', 0))
            users = str(field.get('userCount', 0))
            alphas = str(field.get('alphaCount', 0))
            dataset = field.get('dataset', {}).get('name', 'Unknown') if isinstance(field.get('dataset'), dict) else 'Unknown'
            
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
        
        lines.append("")
    
    # Write to file
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    
    total_fields = sum(len(fields) for fields in categorized_fields.values()) if categorized else len(usa_fields)
    print(f"Generated {output_path} with {total_fields} fields")

def main():
    """Main function to execute the script."""
    # Define paths using the project structure
    project_root = Path(__file__).resolve().parents[2]
    metadata_file = project_root / "data" / "processed" / "datasets" / "field_metadata.json"
    output_file = project_root / "reference_documentation" / "datasets_usa.md"
    
    # Verify input file exists
    if not metadata_file.exists():
        print(f"Error: Metadata file not found at {metadata_file}")
        # Try alternative location
        metadata_file = project_root / "data" / "processed" / "datasets" / "wq_datasets_full.json"
        if not metadata_file.exists():
            print(f"Error: Alternative metadata file not found at {metadata_file}")
            return
    
    try:
        # Load metadata
        print("Loading field metadata...")
        metadata = load_field_metadata(str(metadata_file))
        print(f"Loaded {len(metadata)} fields from metadata file")
        
        # Generate the markdown file with strategy categorization
        print("Generating datasets_usa.md with strategy categorization...")
        generate_datasets_usa_md(metadata, str(output_file), categorized=True)
        
        print("Script completed successfully!")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()