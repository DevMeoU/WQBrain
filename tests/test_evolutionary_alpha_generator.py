"""
Test script for Evolutionary Alpha Generator
"""

import sys
from pathlib import Path

# Add src to path for imports
project_root = Path(__file__).parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from alpha_generator.engines.evolutionary_alpha_generator import EvolutionaryAlphaGenerator

def test_generation_1():
    """Test Generation 1 alpha generation."""
    print("Testing Generation 1 alpha generation...")
    
    generator = EvolutionaryAlphaGenerator()
    alphas = generator.generate_evolutionary_alphas(generation=1)
    
    assert len(alphas) == 3, f"Expected 3 alphas, got {len(alphas)}"
    
    # Check that we have the expected types
    alpha_types = [alpha["type"] for alpha in alphas]
    expected_types = ["sharpe_max", "balanced", "fitness_max"]
    for expected_type in expected_types:
        assert expected_type in alpha_types, f"Missing alpha type: {expected_type}"
    
    # Check that all alphas have scoring
    for alpha in alphas:
        assert "scoring" in alpha, f"Alpha missing scoring: {alpha}"
        scoring = alpha["scoring"]
        assert "label" in scoring, f"Scoring missing label: {scoring}"
        assert "sharpe" in scoring, f"Scoring missing sharpe: {scoring}"
        assert "fitness" in scoring, f"Scoring missing fitness: {scoring}"
        assert "turnover" in scoring, f"Scoring missing turnover: {scoring}"
        assert "explanation" in scoring, f"Scoring missing explanation: {scoring}"
    
    print("Generation 1 test passed!")
    return alphas

def test_generation_2():
    """Test Generation 2 alpha generation."""
    print("Testing Generation 2 alpha generation...")
    
    # First generate Generation 1 alphas
    gen1_alphas = test_generation_1()
    
    # Then generate Generation 2 variants
    generator = EvolutionaryAlphaGenerator()
    alphas = generator.generate_evolutionary_alphas(gen1_alphas, generation=2)
    
    assert len(alphas) == 6, f"Expected 6 alphas, got {len(alphas)}"
    
    # Check that all alphas have parent IDs
    for alpha in alphas:
        assert "parent_id" in alpha, f"Alpha missing parent_id: {alpha}"
        assert alpha["parent_id"].startswith("1."), f"Invalid parent_id: {alpha['parent_id']}"
    
    print("Generation 2 test passed!")
    return alphas

def test_generation_3():
    """Test Generation 3 alpha generation."""
    print("Testing Generation 3 alpha generation...")
    
    # First generate Generation 2 alphas
    gen2_alphas = test_generation_2()
    
    # Then generate Generation 3 subvariants
    generator = EvolutionaryAlphaGenerator()
    alphas = generator.generate_evolutionary_alphas(gen2_alphas, generation=3)
    
    assert len(alphas) == 12, f"Expected 12 alphas, got {len(alphas)}"
    
    # Check that all alphas have parent IDs
    for alpha in alphas:
        assert "parent_id" in alpha, f"Alpha missing parent_id: {alpha}"
        assert alpha["parent_id"].startswith("2."), f"Invalid parent_id: {alpha['parent_id']}"
    
    print("Generation 3 test passed!")
    return alphas

def test_formatting():
    """Test output formatting."""
    print("Testing output formatting...")
    
    generator = EvolutionaryAlphaGenerator()
    alphas = generator.generate_evolutionary_alphas(generation=1)
    
    output = generator.format_output(alphas)
    
    # Check that output contains expected elements
    assert "|" in output, "Output missing separator"
    assert "Sharpe:" in output, "Output missing Sharpe score"
    assert "Fitness:" in output, "Output missing Fitness score"
    assert "Turnover:" in output, "Output missing Turnover score"
    assert "🔥" in output or "👍" in output or "⚠" in output, "Output missing label emoji"
    
    print("Formatting test passed!")
    print("Sample output:")
    print(output[:500] + "..." if len(output) > 500 else output)

def test_complete_evolution():
    """Test complete evolutionary process."""
    print("Testing complete evolutionary process...")
    
    # Test all generations
    gen1_alphas = test_generation_1()
    gen2_alphas = test_generation_2()
    gen3_alphas = test_generation_3()
    test_formatting()
    
    print("Complete evolutionary process test passed!")
    
    # Print summary
    print(f"\nEvolution Summary:")
    print(f"Generation 1: {len(gen1_alphas)} alphas")
    print(f"Generation 2: {len(gen2_alphas)} variants")
    print(f"Generation 3: {len(gen3_alphas)} subvariants")
    print(f"Total: {len(gen1_alphas) + len(gen2_alphas) + len(gen3_alphas)} alphas")

if __name__ == "__main__":
    print("Running Evolutionary Alpha Generator Tests")
    print("=" * 50)
    
    try:
        test_complete_evolution()
        print("\n" + "=" * 50)
        print("All tests passed! 🎉")
    except Exception as e:
        print(f"\nTest failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)