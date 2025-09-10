#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script for Configuration-Based Strategy Simulation

This script demonstrates how to use the new config_strategy_runner module
to find and simulate strategies based on configuration parameters.
"""

import sys
import json
from pathlib import Path

# Add AlphaGenerator to path
sys.path.append(str(Path(__file__).parent / "AlphaGenerator"))

def test_config_simulation():
    """Test the configuration-based strategy simulation."""
    
    print("🧪 Testing Configuration-Based Strategy Simulation")
    print("=" * 60)
    
    try:
        from config_strategy_runner import ConfigStrategyRunner
        
        # Initialize runner
        runner = ConfigStrategyRunner()
        
        print("✅ ConfigStrategyRunner initialized successfully")
        
        # Test configuration parsing
        print("\n📋 Testing Configuration File Parsing:")
        
        # Test both file formats
        config_files = [
            "config/sample_strategy_config.txt",
            "config/sample_strategy_config.json"
        ]
        
        for config_file in config_files:
            config_path = Path(config_file)
            if config_path.exists():
                try:
                    config = runner.parse_config_file(str(config_path))
                    print(f"  ✅ {config_file}: {len(config)} parameters parsed")
                    print(f"     Region: {config.get('region', 'N/A')}")
                    print(f"     Universe: {config.get('universe', 'N/A')}")
                    print(f"     Delay: {config.get('delay', 'N/A')}")
                except Exception as e:
                    print(f"  ❌ {config_file}: Failed - {e}")
            else:
                print(f"  ⚠️  {config_file}: File not found")
        
        # Test template generation
        print("\n📝 Configuration Template:")
        template = runner.generate_config_template()
        print("  ✅ Template generated successfully")
        print(f"     Length: {len(template)} characters")
        
        # Test strategy search (mock)
        print("\n🔍 Testing Strategy Search:")
        mock_config = {
            "region": "USA",
            "universe": "TOP3000",
            "delay": 1
        }
        
        strategies = runner.find_matching_strategies(mock_config)
        print(f"  ✅ Search completed: {len(strategies)} strategies found")
        
        if strategies:
            print(f"     Sample strategy: {strategies[0].get('alpha_id', 'N/A')}")
        
        # Test mock simulation
        print("\n⚡ Testing Strategy Simulation:")
        if strategies:
            mock_strategy = strategies[0] if strategies else {
                "alpha_id": "test_alpha_001",
                "expression": "rank(close / delay(close, 20))",
                "region": "USA"
            }
            
            result = runner.simulate_strategy(mock_strategy, mock_config)
            print("  ✅ Simulation completed")
            print(f"     Strategy: {result.get('strategy_name', 'N/A')}")
            print(f"     Region: {result.get('region_code', 'N/A')}")
            
            metrics = result.get('simulation_metrics', {})
            if metrics:
                print(f"     Status: {metrics.get('status', 'N/A')}")
                if 'sharpe_ratio' in metrics:
                    print(f"     Sharpe Ratio: {metrics['sharpe_ratio']}")
        
        # Test full workflow
        print("\n🚀 Testing Full Configuration Workflow:")
        if Path("config/sample_strategy_config.json").exists():
            full_results = runner.run_config_simulation("config/sample_strategy_config.json")
            print("  ✅ Full workflow completed")
            
            if "error" in full_results:
                print(f"     Error: {full_results['error']}")
            elif "result" in full_results:
                print(f"     Result: {full_results['result']}")
            else:
                results = full_results.get('simulation_results', [])
                print(f"     Strategies processed: {len(results)}")
                print(f"     Total found: {full_results.get('total_strategies_found', 0)}")
        
        print("\n" + "=" * 60)
        print("✅ Configuration-Based Strategy Simulation testing completed!")
        
        print("\n📖 Usage Examples:")
        print("1. Command line usage:")
        print("   python AlphaGenerator/config_strategy_runner.py config/sample_strategy_config.json")
        print("\n2. Python API usage:")
        print("   from config_strategy_runner import ConfigStrategyRunner")
        print("   runner = ConfigStrategyRunner()")
        print("   results = runner.run_config_simulation('config.json')")
        
        print("\n3. Integration with Brainiac pipeline:")
        print("   - Place config files in config/ directory")
        print("   - Strategies automatically matched from alpha_results.db")
        print("   - Results submitted to simulation API")
        print("   - Compatible with existing WorldQuant BRAIN integration")
        
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        print("Make sure you're running from the project root directory")
    except Exception as e:
        print(f"❌ Test failed: {e}")


if __name__ == "__main__":
    test_config_simulation()