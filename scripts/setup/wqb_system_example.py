#!/usr/bin/env python3
"""
Example script demonstrating the WorldQuant BRAIN Alpha Generation System.

This script shows how to use the system for basic alpha generation and analysis.
Run this after setting up your configuration files.

Usage:
    python example_usage.py
"""

import asyncio
import json
import os
from pathlib import Path

# Import our system modules
from main import AlphaSystemPipeline, create_sample_config
from config import Config


async def example_basic_generation():
    """Example: Basic alpha generation."""
    print("🚀 Example 1: Basic Alpha Generation")
    print("=" * 50)
    
    try:
        # Initialize system
        system = AlphaSystemPipeline("config.json")
        
        # Generate 10 alphas for quick demonstration
        results = await system.run_generation_only(n_alphas=10, region="USA")
        
        print(f"✅ Generated {results['total_generated']} alphas")
        print(f"📝 Filtered to {results['total_filtered']} unique alphas")
        print(f"💾 Results saved with timestamp: {results['generation_timestamp']}")
        
        # Show sample alphas
        alphas = results['alphas'][:3]  # Show first 3
        print(f"\n📊 Sample Alphas:")
        for i, alpha in enumerate(alphas, 1):
            expr = alpha.get('fast_expression', 'N/A')
            print(f"  {i}. {expr}")
        
        system.cleanup()
        return results
        
    except Exception as e:
        print(f"❌ Error in basic generation: {e}")
        return None


async def example_full_pipeline():
    """Example: Full pipeline with backtesting."""
    print("\n🎯 Example 2: Full Pipeline (Generation + Backtesting)")
    print("=" * 60)
    
    try:
        # Initialize system
        system = AlphaSystemPipeline("config.json")
        
        # Run full pipeline with 5 alphas (small number for demo)
        results = await system.run_full_pipeline(n_alphas=5, region="USA")
        
        print(f"🎉 Full pipeline completed!")
        print(f"📈 Generated: {results['total_generated']} alphas")
        print(f"🧪 Backtested: {results['total_backtested']} alphas")
        print(f"⭐ Best Sharpe: {results['best_sharpe']:.3f}")
        print(f"📊 Average Fitness: {results['avg_fitness']:.3f}")
        
        # Show top performing alphas
        alphas = results['alphas']
        if alphas:
            # Sort by Sharpe ratio
            top_alphas = sorted(alphas, key=lambda x: x.get('sharpe_ratio', 0), reverse=True)[:3]
            
            print(f"\n🏆 Top 3 Alphas by Sharpe Ratio:")
            for i, alpha in enumerate(top_alphas, 1):
                expr = alpha.get('fast_expression', 'N/A')
                sharpe = alpha.get('sharpe_ratio', 0)
                fitness = alpha.get('fitness', 0)
                print(f"  {i}. Sharpe: {sharpe:.3f}, Fitness: {fitness:.3f}")
                print(f"     Expression: {expr}")
        
        system.cleanup()
        return results
        
    except Exception as e:
        print(f"❌ Error in full pipeline: {e}")
        return None


async def example_analysis_only():
    """Example: Analysis of existing results."""
    print("\n📊 Example 3: Analysis of Existing Results")
    print("=" * 50)
    
    try:
        # Find latest results file
        import glob
        result_files = glob.glob("*_results_*.json")
        
        if not result_files:
            print("⚠️  No existing results found. Run generation first.")
            return
        
        latest_file = max(result_files, key=os.path.getctime)
        print(f"📁 Using latest results file: {latest_file}")
        
        # Initialize system
        system = AlphaSystemPipeline("config.json")
        
        # Run analysis
        alphas = await system.run_analysis_only(results_file=latest_file)
        
        print(f"✅ Analysis completed for {len(alphas)} alphas")
        print(f"📈 Performance report generated")
        
        system.cleanup()
        return alphas
        
    except Exception as e:
        print(f"❌ Error in analysis: {e}")
        return None


def check_configuration():
    """Check if configuration files exist and are valid."""
    print("🔧 Checking Configuration")
    print("=" * 30)
    
    config_file = Path("config.json")
    env_file = Path(".env")
    
    if not config_file.exists():
        print("❌ config.json not found")
        print("💡 Creating sample configuration...")
        create_sample_config()
        print("✅ Sample configuration created as config_sample.json")
        print("📝 Please copy to config.json and update with your credentials")
        return False
    
    if not env_file.exists():
        print("❌ .env file not found")
        print("💡 Please copy .env.template to .env and fill in your credentials")
        return False
    
    # Try to load configuration
    try:
        config = Config("config.json")
        print("✅ Configuration loaded successfully")
        
        # Check essential settings
        if not config.get('wqb', {}).get('email'):
            print("⚠️  WQB email not configured")
        
        if not config.get('openai', {}).get('api_key'):
            print("⚠️  OpenAI API key not configured")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False


async def main():
    """Main example function."""
    print("🌟 WorldQuant BRAIN Alpha Generation System - Examples")
    print("=" * 60)
    
    # Check configuration
    if not check_configuration():
        print("\n❌ Configuration check failed. Please set up your configuration files.")
        print("\nSteps to set up:")
        print("1. Copy .env.template to .env")
        print("2. Fill in your WQB and OpenAI credentials in .env")
        print("3. Copy config_sample.json to config.json")
        print("4. Customize config.json if needed")
        return
    
    print("\n✅ Configuration check passed!")
    
    # Run examples
    try:
        # Example 1: Basic generation
        gen_results = await example_basic_generation()
        
        if gen_results:
            # Example 2: Full pipeline (only if basic generation worked)
            full_results = await example_full_pipeline()
            
            if full_results:
                # Example 3: Analysis
                await example_analysis_only()
        
        print("\n🎯 Examples completed!")
        print("\nNext steps:")
        print("- Review the generated result files")
        print("- Adjust configuration for your needs")
        print("- Run with more alphas: python main.py --mode full --n-alphas 50")
        print("- Enable web dashboard in config.json for interactive analysis")
        
    except KeyboardInterrupt:
        print("\n⏹️ Examples interrupted by user")
    except Exception as e:
        print(f"\n❌ Example error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Set up event loop policy for Windows
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    asyncio.run(main())