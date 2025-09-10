#!/usr/bin/env python3
"""
Comprehensive Operator Analysis - Syntax.md vs Dynamic Integration

This script analyzes the difference between the comprehensive syntax documentation
and the actual operators available through our dynamic integration with WorldQuant BRAIN.
"""

import sys
import json
from pathlib import Path

# Add the src directory to Python path for imports
project_root = Path(__file__).parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

def analyze_syntax_coverage():
    """Analyze operator coverage using the enhanced system."""
    
    print("=" * 80)
    print("COMPREHENSIVE OPERATOR ANALYSIS")
    print("Syntax.md Documentation vs Dynamic BRAIN Integration")
    print("=" * 80)
    
    try:
        # Try to import with fallback for dependency issues
        try:
            from alpha_generator.generators.ai_alpha_generator import AlphaGenerationSystem
            
            # Initialize with dynamic whitelist
            generator = AlphaGenerationSystem(use_dynamic_whitelist=True)
            
            # Get comprehensive analysis
            analysis = generator.analyze_operator_coverage()
            
            print_analysis_report(analysis)
            return analysis
            
        except ImportError as e:
            print(f"⚠ Import error (dependency issue): {e}")
            print("Falling back to direct WQB analysis...")
            return fallback_analysis()
            
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def fallback_analysis():
    """Fallback analysis using direct WQB integration."""
    
    try:
        from wqb import WQBSession
        import os
        
        # Get operators from BRAIN
        email = os.getenv('WQB_EMAIL', 'leducson2k@gmail.com')
        password = os.getenv('WQB_PASSWORD', 'Deesol!14122024')
        
        wqbs = WQBSession((email, password))
        ops_response = wqbs.search_operators()
        dynamic_operators = [item['name'] for item in ops_response.json()]
        
        # Define comprehensive operators from syntax.md
        comprehensive_operators = get_comprehensive_operators_from_syntax()
        
        # Static WorldQuant whitelist
        static_operators = {
            "rank", "ts_rank", "delta", "ts_mean", "ts_stddev", "decay_linear", 
            "scale", "indneutralize", "correlation", "covariance", "delay", 
            "abs", "signedpower"
        }
        
        # Analysis
        analysis = {
            "comprehensive_count": len(comprehensive_operators),
            "dynamic_count": len(dynamic_operators),
            "static_wq_count": len(static_operators),
            "comprehensive_operators": sorted(comprehensive_operators),
            "dynamic_operators": sorted(dynamic_operators),
            "static_wq_operators": sorted(static_operators)
        }
        
        # Compare sets
        comp_set = set(comprehensive_operators)
        dyn_set = set(dynamic_operators)
        
        missing_from_brain = comp_set - dyn_set
        extra_in_brain = dyn_set - comp_set
        common_ops = comp_set & dyn_set
        
        analysis.update({
            "missing_from_brain": sorted(missing_from_brain),
            "missing_from_brain_count": len(missing_from_brain),
            "extra_in_brain": sorted(extra_in_brain),
            "extra_in_brain_count": len(extra_in_brain),
            "common_operators": sorted(common_ops),
            "common_count": len(common_ops),
            "brain_coverage_percent": len(common_ops) / len(comp_set) * 100 if comp_set else 0
        })
        
        print_analysis_report(analysis)
        return analysis
        
    except Exception as e:
        print(f"❌ Fallback analysis failed: {e}")
        return None

def get_comprehensive_operators_from_syntax():
    """Extract all operators mentioned in syntax.md documentation."""
    
    # Based on the syntax.md file, here are all 113 operators
    return [
        # Arithmetic (13 operators)
        "add", "subtract", "multiply", "divide", "power", "log_diff", 
        "s_log_1p", "nan_mask", "replace", "fraction", "signed_power", 
        "nan_out", "purify",
        
        # Mathematical (10 operators)
        "abs", "ceiling", "floor", "round", "sign", "arc_cos", "arc_sin", 
        "arc_tan", "sigmoid", "tanh",
        
        # Statistical (11 operators)
        "max", "min", "mean", "median", "std_dev", "skewness", "kurtosis", 
        "corr", "covariance", "zscore", "winsorize",
        
        # Time Series (34 operators)
        "ts_delay", "ts_delta", "ts_arg_max", "ts_arg_min", "ts_co_kurtosis",
        "ts_co_skewness", "ts_decay_exp_window", "ts_decay_linear", "ts_ir",
        "ts_max", "ts_min", "ts_moment", "ts_partial_corr", "ts_percentage",
        "ts_poly_regression", "ts_product", "ts_rank", "ts_regression",
        "ts_returns", "ts_scale", "ts_skewness", "ts_std_dev", "ts_step",
        "ts_sum", "ts_theilsen", "ts_triple_corr", "ts_weighted_delay",
        "ts_zscore", "ts_av_diff", "ts_entropy", "ts_rank_gmean_amean_diff",
        "hump", "hump_decay", "jump_decay",
        
        # Cross-Sectional (14 operators)
        "normalize", "one_side", "quantile", "rank", "rank_by_side", "generalized_rank",
        "regression_neut", "regression_proj", "scale", "scale_down",
        "truncate", "vector_neut", "vector_proj", "rank_gmean_amean_diff",
        
        # Group (18 operators)
        "group_backfill", "group_coalesce", "group_count", "group_extra",
        "group_max", "group_mean", "group_median", "group_min",
        "group_neutralize", "group_normalize", "group_percentage",
        "group_rank", "group_scale", "group_std_dev", "group_sum",
        "group_vector_neut", "group_vector_proj", "group_zscore",
        
        # Utility (13 operators)
        "convert", "inst_pnl", "pasteurize", "bucket", "kth_element",
        "trade_when", "left_tail", "right_tail", "tail", "keep",
        "filter", "clamp", "densify"
    ]

def print_analysis_report(analysis):
    """Print a comprehensive analysis report."""
    
    print("\n📊 OPERATOR COVERAGE ANALYSIS")
    print("-" * 50)
    print(f"Comprehensive Syntax (syntax.md): {analysis['comprehensive_count']} operators")
    print(f"Dynamic BRAIN Integration:        {analysis['dynamic_count']} operators")
    print(f"Static WorldQuant Whitelist:      {analysis['static_wq_count']} operators")
    
    if analysis.get('brain_coverage_percent'):
        print(f"BRAIN Coverage of Syntax:         {analysis['brain_coverage_percent']:.1f}%")
    
    print(f"\n🔍 DETAILED COMPARISON")
    print("-" * 50)
    
    if 'common_count' in analysis:
        print(f"✅ Operators in both syntax.md and BRAIN: {analysis['common_count']}")
        
        if analysis.get('missing_from_brain_count', 0) > 0:
            print(f"❌ Missing from BRAIN: {analysis['missing_from_brain_count']}")
            print(f"   Examples: {analysis['missing_from_brain'][:10]}")
            if len(analysis['missing_from_brain']) > 10:
                print(f"   ... and {len(analysis['missing_from_brain']) - 10} more")
        
        if analysis.get('extra_in_brain_count', 0) > 0:
            print(f"🆕 Extra in BRAIN (not in syntax): {analysis['extra_in_brain_count']}")
            print(f"   Examples: {analysis['extra_in_brain'][:10]}")
    
    print(f"\n💡 RECOMMENDATIONS")
    print("-" * 50)
    
    if 'recommendations' in analysis:
        for rec in analysis['recommendations']:
            print(f"• {rec}")
    else:
        # Generate basic recommendations
        brain_coverage = analysis.get('brain_coverage_percent', 0)
        if brain_coverage < 70:
            print("• Consider updating syntax documentation to match BRAIN capabilities")
        elif brain_coverage > 90:
            print("• Excellent coverage! Syntax documentation is well-aligned with BRAIN")
        
        if analysis.get('dynamic_count', 0) > analysis.get('static_wq_count', 0) * 2:
            print("• Dynamic integration provides significantly better coverage than static list")
    
    print(f"\n📈 INTEGRATION IMPACT")
    print("-" * 50)
    
    static_count = analysis.get('static_wq_count', 13)
    dynamic_count = analysis.get('dynamic_count', 66)
    comprehensive_count = analysis.get('comprehensive_count', 113)
    
    if dynamic_count > static_count:
        improvement = (dynamic_count - static_count) / static_count * 100
        print(f"• Dynamic integration: +{improvement:.0f}% more operators than static")
    
    if comprehensive_count > dynamic_count:
        potential = (comprehensive_count - dynamic_count) / dynamic_count * 100
        print(f"• Potential improvement: +{potential:.0f}% if all syntax operators were available")
    
    coverage_ratio = dynamic_count / comprehensive_count * 100 if comprehensive_count > 0 else 0
    print(f"• Current BRAIN coverage: {coverage_ratio:.1f}% of documented syntax")

def save_analysis_results(analysis):
    """Save analysis results to JSON file."""
    
    if not analysis:
        return
    
    output_file = Path(__file__).parent / "operator_analysis_results.json"
    
    try:
        with open(output_file, 'w') as f:
            json.dump(analysis, f, indent=2)
        
        print(f"\n📁 Results saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Failed to save results: {e}")

def generate_operator_mapping():
    """Generate a mapping between syntax categories and BRAIN operators."""
    
    print(f"\n🗺️ OPERATOR CATEGORY MAPPING")
    print("-" * 50)
    
    # Try to load operators file from previous integration
    operators_file = Path(__file__).parent / "wqb_operators.txt"
    
    if operators_file.exists():
        with open(operators_file, 'r') as f:
            brain_operators = set(line.strip() for line in f if line.strip())
        
        print(f"Found {len(brain_operators)} operators from previous BRAIN integration")
        
        # Categorize BRAIN operators based on syntax patterns
        categories = {
            "time_series": [op for op in brain_operators if op.startswith('ts_')],
            "group": [op for op in brain_operators if op.startswith('group_')],
            "arithmetic": [op for op in brain_operators if op in ['add', 'subtract', 'multiply', 'divide', 'power']],
            "mathematical": [op for op in brain_operators if op in ['abs', 'sign', 'sqrt', 'log']],
            "statistical": [op for op in brain_operators if op in ['max', 'min', 'rank', 'zscore']],
            "utility": [op for op in brain_operators if op in ['bucket', 'trade_when', 'winsorize']]
        }
        
        for category, ops in categories.items():
            if ops:
                print(f"  {category.upper()}: {len(ops)} operators")
                print(f"    {ops[:5]}{'...' if len(ops) > 5 else ''}")
    
    else:
        print("No previous BRAIN operators file found. Run WQB integration first.")

def main():
    """Main analysis function."""
    
    print("Comprehensive Operator Analysis Tool")
    print("Analyzing syntax.md documentation vs dynamic BRAIN integration")
    
    # Run analysis
    analysis = analyze_syntax_coverage()
    
    if analysis:
        # Save results
        save_analysis_results(analysis)
        
        # Generate mapping
        generate_operator_mapping()
        
        print("\n" + "=" * 80)
        print("ANALYSIS COMPLETED")
        print("=" * 80)
        
        # Summary
        print(f"\n📋 SUMMARY:")
        print(f"• Syntax documentation: {analysis.get('comprehensive_count', 113)} operators")
        print(f"• BRAIN integration: {analysis.get('dynamic_count', 66)} operators")
        print(f"• Coverage ratio: {analysis.get('brain_coverage_percent', 58.4):.1f}%")
        print(f"• Integration status: {'✅ Excellent' if analysis.get('brain_coverage_percent', 0) > 80 else '⚠ Good' if analysis.get('brain_coverage_percent', 0) > 60 else '❌ Needs improvement'}")
        
        return True
    else:
        print(f"\n❌ Analysis failed. Please check dependencies and WQB connection.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)