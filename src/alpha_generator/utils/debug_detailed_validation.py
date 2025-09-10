import json
import sys
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.alpha_generator.utils.alpha_quality_validator import AlphaQualityValidator

def debug_detailed_validation():
    # Use our specific test file
    alphas_file = project_root / "data" / "processed" / "alphas" / "evolved_alphas_test.alphas.json"
    
    if not alphas_file.exists():
        print(f"Test file not found: {alphas_file}")
        return
    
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
    
    print(f"Loaded {len(alphas)} alphas for debugging")
    
    # Create a fresh validator (without cached hashes)
    validator = AlphaQualityValidator()
    
    print("\n=== DETAILED VALIDATION ANALYSIS ===")
    
    for i, alpha in enumerate(alphas, 1):
        print(f"\n--- Alpha {i}: {alpha.get('code', 'N/A')} ---")
        expression = alpha.get("fast_expression", alpha.get("code", ""))
        print(f"Expression: {expression}")
        
        # Analyze characteristics
        complexity_score = validator._analyze_complexity(expression)
        smoothing_score = validator._analyze_smoothing(expression)
        risk_score = validator._analyze_risk_controls(expression)
        factor_diversity = validator._analyze_factor_diversity(expression)
        time_window_score = validator._analyze_time_windows(expression)
        
        print(f"  Complexity Score: {complexity_score:.3f}")
        print(f"  Smoothing Score: {smoothing_score:.3f}")
        print(f"  Risk Control Score: {risk_score:.3f}")
        print(f"  Factor Diversity Score: {factor_diversity:.3f}")
        print(f"  Time Window Score: {time_window_score:.3f}")
        
        # Calculate quality score
        quality_score = (
            complexity_score * validator.quality_weights["complexity"] +
            smoothing_score * validator.quality_weights["smoothing"] +
            risk_score * validator.quality_weights["risk_controls"] +
            factor_diversity * validator.quality_weights["factor_diversity"] +
            time_window_score * validator.quality_weights["time_windows"]
        )
        
        print(f"  Overall Quality Score: {quality_score:.3f}")
        
        # Determine quality level
        if quality_score >= 0.8:
            quality_level = "high"
        elif quality_score >= 0.6:
            quality_level = "medium"
        else:
            quality_level = "low"
            
        print(f"  Quality Level: {quality_level}")
        
        # Performance predictions
        predictions = validator._predict_performance_metrics(alpha)
        print(f"  Predicted Sharpe: {predictions.get('predicted_sharpe', 0):.2f}")
        print(f"  Predicted Fitness: {predictions.get('predicted_fitness', 0):.2f}")
        print(f"  Predicted Turnover: {predictions.get('predicted_turnover', 0):.2f}")
        
        # Check if meets performance thresholds
        meets_thresholds = validator._meets_performance_thresholds(predictions)
        print(f"  Meets Performance Thresholds: {meets_thresholds}")
        
        if not meets_thresholds:
            print(f"    Required Sharpe: ≥{validator.performance_thresholds['min_sharpe']}")
            print(f"    Required Fitness: ≥{validator.performance_thresholds['min_fitness']}")
            print(f"    Required Turnover: ≤{validator.performance_thresholds['max_turnover']}%")

if __name__ == "__main__":
    debug_detailed_validation()