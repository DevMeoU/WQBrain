import os
import json
import glob
from datetime import datetime
from schemas import DBSession, AlphaResult

def import_latest_alphas_to_db():
    """
    Import the latest alphas from the processed alphas directory to the database
    """
    # Get all .alphas.json files in the processed alphas directory
    alphas_dir = "data/processed/alphas"
    alphas_files = glob.glob(os.path.join(alphas_dir, "*.alphas.json"))
    
    # Sort files by modification time to get the latest ones
    alphas_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    
    # Use only the 10 most recent files to avoid importing too much data
    recent_files = alphas_files[:10]
    
    print(f"Found {len(alphas_files)} alpha files, processing the {len(recent_files)} most recent ones...")
    
    imported_count = 0
    
    for file_path in recent_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                alphas_data = json.load(f)
            
            # Get file modification time for date_created
            mod_time = os.path.getmtime(file_path)
            date_created = datetime.fromtimestamp(mod_time).isoformat()
            
            # Process each alpha in the file
            for i, alpha in enumerate(alphas_data):
                # Check if this alpha already exists in the database
                existing_alpha = DBSession.query(AlphaResult).filter(
                    AlphaResult.alpha_id == alpha.get("alpha_id", f"{os.path.basename(file_path)}_{i}")
                ).first()
                
                if existing_alpha:
                    print(f"Alpha {alpha.get('alpha_id', f'{os.path.basename(file_path)}_{i}')} already exists, skipping...")
                    continue
                
                # Create a new AlphaResult object
                alpha_result = AlphaResult(
                    alpha_id=alpha.get("alpha_id", f"{os.path.basename(file_path)}_{i}"),
                    alpha_type=alpha.get("generation_info", {}).get("type", "unknown"),
                    author="AI Generator",
                    instrument_type="EQUITY",
                    region=alpha.get("region", "USA"),
                    universe="TOP3000",  # Default value
                    delay=1,  # Default value
                    decay=6,  # Default value
                    neutralization="SUBINDUSTRY",  # Default value
                    truncation=0.1,  # Default value
                    pasteurization="ON",  # Default value
                    unit_handling="VERIFY",  # Default value
                    nan_handling="OFF",  # Default value
                    language="FASTEXPR",  # Default value
                    visualization=False,  # Default value
                    regular_code=alpha.get("code", ""),
                    date_created=date_created,
                    date_submitted=None,
                    date_modified=date_created,
                    name=alpha.get("description", f"Alpha from {os.path.basename(file_path)}"),
                    grade="UNKNOWN",
                    stage="PROCESSED",
                    status="READY_FOR_SIMULATION",
                    is_pnl=0.0,
                    is_book_size=0.0,
                    is_long_count=0,
                    is_short_count=0,
                    is_turnover=0.0,
                    is_returns=0.0,
                    is_drawdown=0.0,
                    is_margin=0.0,
                    is_fitness=0.0,
                    is_sharpe=0.0,
                    is_start_date=date_created.split("T")[0] if "T" in date_created else date_created,
                    alpha_code=alpha.get("code", ""),
                    alpha_link=""
                )
                
                # Add to database
                DBSession.add(alpha_result)
                imported_count += 1
                
        except Exception as e:
            print(f"Error processing file {file_path}: {str(e)}")
            continue
    
    # Commit all changes
    try:
        DBSession.commit()
        print(f"Successfully imported {imported_count} new alphas to the database.")
    except Exception as e:
        DBSession.rollback()
        print(f"Error committing to database: {str(e)}")
    finally:
        DBSession.close()

if __name__ == "__main__":
    import_latest_alphas_to_db()