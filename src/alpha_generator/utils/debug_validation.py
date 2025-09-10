import json
import sys
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.alpha_generator.utils.alpha_quality_validator import AlphaQualityValidator

def debug_full_validation():
    # Try to find a suitable alphas file
    alphas_dir = project_root / "data" / "processed" / "alphas"
    
    # Look for our specific test file first, then fallback to any .alphas.json file
    test_file = alphas_dir / "evolved_alphas_test.alphas.json"
    if test_file.exists():
        alphas_file = test_file
    else:
        # Look for a file that ends with .alphas.json
        alphas_files = list(alphas_dir.glob("*.alphas.json"))
        if not alphas_files:
            print("No alphas files found")
            return
        # Use the first file found
        alphas_file = alphas_files[0]
    
    print(f"Using alphas file: {alphas_file.name}")
    
    # Read alphas from the file
    alphas = []
    try:
        with open(alphas_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                alphas = data
            elif isinstance(data, dict) and "alphas" in data:
                alphas = data["alphas"]
            else:
                print(f"Unexpected file format in {alphas_file}")
                return
    except Exception as e:
        print(f"Error reading {alphas_file}: {e}")
        return
    
    # Take only first 10 alphas for debugging (or all if less than 10)
    alphas = alphas[:10] if len(alphas) > 10 else alphas
    print(f"Loaded {len(alphas)} alphas for debugging")
    
    # Create a fresh validator (without cached hashes)
    validator = AlphaQualityValidator()
    
    print("\n=== STEP-BY-STEP VALIDATION ===")
    
    # Step 1: Remove duplicates
    print(f"Step 1: Remove duplicates")
    unique_alphas = validator._remove_duplicates(alphas)
    print(f"  Result: {len(unique_alphas)}/{len(alphas)} alphas remain")
    
    # Step 2: Performance filtering
    print(f"Step 2: Performance filtering")
    performance_filtered = validator._filter_by_performance(unique_alphas)
    print(f"  Result: {len(performance_filtered)}/{len(unique_alphas)} alphas remain")
    
    # Show which ones passed performance filtering
    for i, alpha in enumerate(performance_filtered):
        predictions = alpha.get("performance_predictions", {})
        print(f"    Alpha {i+1}: {alpha.get('code', 'N/A')[:50]}...")
        print(f"      Sharpe: {predictions.get('predicted_sharpe', 0):.2f}")
        print(f"      Fitness: {predictions.get('predicted_fitness', 0):.2f}")
        print(f"      Turnover: {predictions.get('predicted_turnover', 0):.2f}")
    
    # Step 3: Quality scoring
    print(f"Step 3: Quality scoring")
    quality_scored = validator._score_alpha_quality(performance_filtered)
    print(f"  Result: {len(quality_scored)} alphas scored")
    
    # Show quality scores
    for i, alpha in enumerate(quality_scored):
        print(f"    Alpha {i+1}: {alpha.get('code', 'N/A')[:50]}...")
        print(f"      Quality Score: {alpha.get('quality_score', 0):.2f}")
        print(f"      Quality Level: {alpha.get('quality_level', 'N/A')}")
    
    # Step 4: Quality filtering
    print(f"Step 4: Quality filtering")
    final_alphas = validator._filter_by_quality(quality_scored)
    print(f"  Result: {len(final_alphas)}/{len(quality_scored)} alphas remain")
    
    # Show final alphas
    for i, alpha in enumerate(final_alphas):
        print(f"    Final Alpha {i+1}: {alpha.get('code', 'N/A')[:50]}...")
        print(f"      Quality Level: {alpha.get('quality_level', 'N/A')}")
    
    print(f"\n=== FINAL RESULT ===")
    print(f"Final validated alphas: {len(final_alphas)}/{len(alphas)}")

if __name__ == "__main__":
    debug_full_validation()