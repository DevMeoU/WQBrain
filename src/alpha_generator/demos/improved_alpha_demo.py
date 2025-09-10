"""
Demo script for the Improved Alpha Engine

This script demonstrates how to use the improved alpha engine to generate 
performance-optimized alphas that address the key issues identified in backtesting:
- Sharpe ratio ≥ 1.25
- Fitness ≥ 1.0
- Turnover ≤ 70%
- Reduced position concentration
"""

import os
import sys
import json
from pathlib import Path

# Standardized path setup consistent with other modules
project_root = Path(__file__).parents[3]
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from utils.path_setup import standard_setup
standard_setup()

from alpha_generator.engines.improved_alpha_engine import ImprovedAlphaEngine, generate_performance_optimized_alphas
from alpha_generator.workflows.performance_optimized_workflow import PerformanceOptimizedWorkflow

def demo_improved_alpha_generation():
    """Demonstrate the improved alpha generation engine."""
    
    print("=" * 80)
    print("BRAINAC IMPROVED ALPHA GENERATION DEMO")
    print("=" * 80)
    print("This demo showcases the performance-optimized alpha engine that addresses:")
    print("- Sharpe ratio ≥ 1.25")
    print("- Fitness ≥ 1.0")
    print("- Turnover ≤ 70%")
    print("- Reduced position concentration")
    print()
    
    # Method 1: Direct function call
    print("Method 1: Direct function call")
    print("-" * 40)
    
    strategies = generate_performance_optimized_alphas(n_strategies=10, region="USA", hybridization_rate=0.5)
    
    print(f"Generated {len(strategies)} performance-optimized strategies:")
    
    for i, strategy in enumerate(strategies, 1):
        print(f"\n[{i:02d}] {strategy['natural_spec']}")
        print(f"     Expression: {strategy['fast_expression']}")
        print(f"     Type: {strategy['generation_info']['type']}")
        print(f"     Valid: {'✓' if strategy['metadata']['validation']['syntax_ok'] else '✗'}")
        
        # Show performance projections
        projections = strategy['metadata'].get('performance_projections', {})
        if projections:
            print(f"     Projected Sharpe: {projections.get('expected_sharpe', 'N/A')}")
            print(f"     Projected Fitness: {projections.get('expected_fitness', 'N/A')}")
            print(f"     Projected Turnover: {projections.get('expected_turnover', 'N/A')}%")
    
    # Method 2: Using the engine class directly
    print("\n\nMethod 2: Using ImprovedAlphaEngine class")
    print("-" * 40)
    
    engine = ImprovedAlphaEngine()
    strategies2 = engine.generate_improved_alphas(n_strategies=5, region="USA", hybridization_rate=0.6)
    
    print(f"Generated {len(strategies2)} strategies using engine class:")
    
    for i, strategy in enumerate(strategies2, 1):
        print(f"\n[{i:02d}] {strategy['natural_spec']}")
        print(f"     Expression: {strategy['fast_expression']}")
        print(f"     Factors: {', '.join(strategy['generation_info'].get('factors', []))}")
        
        # Show if smoothing and risk controls were applied
        gen_info = strategy['generation_info']
        print(f"     Smoothing: {'✓' if gen_info.get('smoothing_applied') else '✗'}")
        print(f"     Risk Controls: {'✓' if gen_info.get('risk_controls_applied') else '✗'}")
    
    # Method 3: Using the workflow
    print("\n\nMethod 3: Using PerformanceOptimizedWorkflow")
    print("-" * 40)
    
    workflow = PerformanceOptimizedWorkflow()
    batch_result = workflow.generate_performance_optimized_batch(region="USA")
    
    print(f"Generated batch with {batch_result['validation']['total_strategies']} strategies")
    print(f"Quality score: {batch_result['validation']['quality_score']:.2f}")
    
    perf_metrics = batch_result['validation']['performance_metrics']
    print(f"Performance Compliance:")
    print(f"  - Sharpe ≥ 1.25: {perf_metrics['sharpe_compliance_rate']:.1%}")
    print(f"  - Turnover ≤ 70%: {perf_metrics['turnover_compliance_rate']:.1%}")
    print(f"  - Fitness ≥ 1.0: {perf_metrics['fitness_compliance_rate']:.1%}")
    
    # Show first strategy from the batch
    if batch_result['strategies']:
        first_strategy = batch_result['strategies'][0]
        print(f"\nFirst strategy example:")
        print(f"  {first_strategy['natural_spec']}")
        print(f"  Expression: {first_strategy['fast_expression']}")

def compare_with_traditional():
    """Compare improved engine with traditional engine."""
    
    print("\n\n" + "=" * 80)
    print("COMPARISON: Traditional vs Improved Alpha Engines")
    print("=" * 80)
    
    # Traditional approach
    from ..engines.alpha_generation_engine import AlphaGenerationEngine
    traditional_engine = AlphaGenerationEngine()
    traditional_strategies = traditional_engine.generate_alphas(n_strategies=5, region="USA")
    
    # Improved approach
    improved_strategies = generate_performance_optimized_alphas(n_strategies=5, region="USA")
    
    print("Traditional Engine Results:")
    print("-" * 30)
    for i, strategy in enumerate(traditional_strategies, 1):
        print(f"[{i}] {strategy['natural_spec']}")
        print(f"    Length: {len(strategy['fast_expression'])} chars")
        print(f"    Valid: {'✓' if strategy['metadata']['validation']['syntax_ok'] else '✗'}")
        print()
    
    print("Improved Engine Results:")
    print("-" * 30)
    for i, strategy in enumerate(improved_strategies, 1):
        print(f"[{i}] {strategy['natural_spec']}")
        print(f"    Length: {len(strategy['fast_expression'])} chars")
        print(f"    Valid: {'✓' if strategy['metadata']['validation']['syntax_ok'] else '✗'}")
        
        # Show performance projections
        projections = strategy['metadata'].get('performance_projections', {})
        if projections:
            print(f"    Projected Sharpe: {projections.get('expected_sharpe')}")
            print(f"    Projected Turnover: {projections.get('expected_turnover')}%")
        print()

if __name__ == "__main__":
    demo_improved_alpha_generation()
    compare_with_traditional()
    
    print("\n" + "=" * 80)
    print("DEMO COMPLETED SUCCESSFULLY")
    print("=" * 80)
    print("The improved alpha engine provides:")
    print("1. Multi-factor combination with balanced weighting")
    print("2. Extended time windows for stability (60-120 days)")
    print("3. Multi-layer smoothing to reduce turnover")
    print("4. Proper risk controls (winsorization, scaling, neutralization)")
    print("5. Hybrid combinations from different alpha groups")
    print("6. Enhanced validation with performance projections")