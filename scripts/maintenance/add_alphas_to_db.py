import sqlite3
import json
from datetime import datetime
from pathlib import Path

def add_alphas_to_database():
    # Connect to the database
    conn = sqlite3.connect('src/simulation/alphas/alpha_results.db')
    cursor = conn.cursor()
    
    # Read the alphas from the JSONL file
    alphas_file = Path('data/processed/alphas/alphas.jsonl')
    if not alphas_file.exists():
        print("Alphas file not found")
        return
    
    alphas = []
    with open(alphas_file, 'r') as f:
        lines = f.readlines()
        alphas = [json.loads(line) for line in lines]
    
    # Current timestamp
    current_time = datetime.now().isoformat()
    
    # Base data for all alphas
    base_data = {
        'region': 'USA',
        'universe': 'TOP3000',
        'delay': 1,
        'decay': 6,
        'neutralization': 'subindustry',
        'truncation': 0.012,
        'pasteurization': 'ON',
        'unit_handling': 'Verify',
        'nan_handling': 'OFF',
        'instrument_type': 'Equity',
        'status': 'READY'
    }
    
    # Add each alpha to the database
    for i, alpha in enumerate(alphas):
        data = base_data.copy()
        data.update({
            'alpha_id': alpha['alpha_id'],
            'alpha_code': alpha['code'],
            'name': alpha['description'],
            'date_created': current_time,
            'date_submitted': current_time
        })
        
        # Create the query
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        query = f'INSERT INTO alpha_results ({columns}) VALUES ({placeholders})'
        
        # Execute the query
        cursor.execute(query, list(data.values()))
        print(f"Added alpha {i+1}: {alpha['alpha_id']}")
    
    # Commit and close
    conn.commit()
    conn.close()
    print(f"Successfully added {len(alphas)} alphas to the database")

if __name__ == "__main__":
    add_alphas_to_database()