#!/usr/bin/env python3
"""
Main entry point for the WorldQuant BRAIN Alpha Generation System.

This system provides a comprehensive solution for alpha generation, backtesting,
performance analysis, and idea filtering using WorldQuant BRAIN platform.

Modules:
1. Auto Alpha Generator & Tester - WQB connection, operator fetching, alpha generation, backtesting
2. Alpha Performance Dashboard - Results analysis, top performers, field usage
3. Idea Filter - Duplicate removal, performance filtering, validation

Author: AI Assistant
Created: 2024
Python: >=3.11
"""

import asyncio
import json
import os
import sys
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

# Import our modules
from config import Config
from logger_config import setup_logging
from alpha_generator import AutoAlphaGenerator
from performance_dashboard import PerformanceDashboard, WebDashboard
from idea_filter import IdeaFilter


class AlphaSystemPipeline:
    """Main pipeline orchestrator for the alpha generation system."""
    
    def __init__(self, config_file: str = "config.json"):
        """Initialize the alpha system pipeline."""
        self.config = Config(config_file)
        self.logger = setup_logging(self.config.get('logging', {}))
        
        self.logger.info("Initializing Alpha System Pipeline...")
        
        # Initialize modules
        self.alpha_generator = AutoAlphaGenerator(self.config)
        self.dashboard = PerformanceDashboard(self.config)
        self.idea_filter = IdeaFilter(self.config)
        
        # Initialize web dashboard if enabled
        if self.config.get('dashboard', {}).get('enable_web', False):
            self.web_dashboard = WebDashboard(self.config)
        else:
            self.web_dashboard = None
        
        self.logger.info("Alpha System Pipeline initialized successfully")
    
    async def run_full_pipeline(self, n_alphas: int = 50, region: str = "USA") -> Dict[str, Any]:
        """Run the complete pipeline: generation -> backtesting -> analysis."""
        self.logger.info(f"Starting full pipeline for {n_alphas} alphas in {region}")
        
        try:
            # Step 1: Generate alphas
            self.logger.info("Step 1: Generating alphas...")
            alphas = await self.alpha_generator.generate_alphas_async(
                n_alphas=n_alphas,
                region=region
            )
            self.logger.info(f"Generated {len(alphas)} alphas")
            
            # Step 2: Filter and deduplicate
            self.logger.info("Step 2: Filtering and deduplicating alphas...")
            filtered_alphas = await self.idea_filter.filter_alphas_async(alphas)
            self.logger.info(f"Filtered to {len(filtered_alphas)} unique alphas")
            
            # Step 3: Backtest alphas
            self.logger.info("Step 3: Running backtests...")
            backtest_results = await self.alpha_generator.backtest_alphas_async(
                filtered_alphas,
                region=region
            )
            self.logger.info(f"Completed backtesting for {len(backtest_results)} alphas")
            
            # Step 4: Performance analysis
            self.logger.info("Step 4: Analyzing performance...")
            performance_analysis = await self.dashboard.analyze_performance(backtest_results)
            
            # Step 5: Generate reports
            self.logger.info("Step 5: Generating reports...")
            await self.dashboard.generate_performance_report(backtest_results)
            
            # Step 6: Start web dashboard if enabled
            if self.web_dashboard:
                self.logger.info("Step 6: Starting web dashboard...")
                await self.web_dashboard.start_dashboard(backtest_results)
            
            # Compile final results
            results = {
                "pipeline_timestamp": datetime.now().isoformat(),
                "total_generated": len(alphas),
                "total_filtered": len(filtered_alphas),
                "total_backtested": len(backtest_results),
                "region": region,
                "performance_summary": performance_analysis,
                "best_sharpe": max([r.get('sharpe_ratio', 0) for r in backtest_results], default=0),
                "avg_fitness": sum([r.get('fitness', 0) for r in backtest_results]) / len(backtest_results) if backtest_results else 0,
                "alphas": backtest_results
            }
            
            # Save complete results
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"full_pipeline_results_{timestamp}.json"
            
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            self.logger.info(f"Full pipeline completed! Results saved to {output_file}")
            return results
            
        except Exception as e:
            self.logger.error(f"Full pipeline failed: {e}")
            raise
    
    async def run_backtest_only(self, input_file: str = None, region: str = "USA") -> Dict[str, Any]:
        """Run only backtesting on existing alphas."""
        self.logger.info("Starting backtest-only pipeline")
        
        try:
            if input_file:
                # Load alphas from specific file
                with open(input_file, 'r') as f:
                    data = json.load(f)
                alphas = data.get('alphas', [])
            else:
                # Find latest generation results
                import glob
                generation_files = glob.glob("generation_results_*.json")
                if not generation_files:
                    raise ValueError("No generation results found. Run generation first.")
                
                latest_file = max(generation_files, key=os.path.getctime)
                self.logger.info(f"Using latest generation file: {latest_file}")
                
                with open(latest_file, 'r') as f:
                    data = json.load(f)
                alphas = data.get('alphas', [])
            
            if not alphas:
                raise ValueError("No alphas found for backtesting")
            
            self.logger.info(f"Found {len(alphas)} alphas for backtesting")
            
            # Run backtests
            backtest_results = await self.alpha_generator.backtest_alphas_async(
                alphas,
                region=region
            )
            
            # Analyze performance
            performance_analysis = await self.dashboard.analyze_performance(backtest_results)
            
            # Generate reports
            await self.dashboard.generate_performance_report(backtest_results)
            
            # Save results
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"backtest_results_{timestamp}.json"
            
            results = {
                "backtest_timestamp": timestamp,
                "total_backtested": len(backtest_results),
                "region": region,
                "performance_summary": performance_analysis,
                "best_sharpe": max([r.get('sharpe_ratio', 0) for r in backtest_results], default=0),
                "alphas": backtest_results
            }
            
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            self.logger.info(f"Backtesting completed! Results saved to {output_file}")
            return results
            
        except Exception as e:
            self.logger.error(f"Backtest pipeline failed: {e}")
            raise
    
    async def run_generation_only(self, n_alphas: int = 50, region: str = "USA") -> Dict[str, Any]:
        """Run only alpha generation without backtesting."""
        self.logger.info(f"Starting generation-only pipeline for {n_alphas} alphas in {region}")
        
        try:
            # Generate alphas
            alphas = await self.alpha_generator.generate_alphas_async(
                n_alphas=n_alphas,
                region=region
            )
            
            self.logger.info(f"Generated {len(alphas)} alphas")
            
            # Filter and validate
            filtered_alphas = await self.idea_filter.filter_alphas_async(alphas)
            
            self.logger.info(f"Filtered to {len(filtered_alphas)} unique alphas")
            
            # Save results
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"generation_results_{timestamp}.json"
            
            results = {
                "generation_timestamp": timestamp,
                "total_generated": len(alphas),
                "total_filtered": len(filtered_alphas),
                "region": region,
                "alphas": filtered_alphas
            }
            
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            self.logger.info(f"Results saved to {output_file}")
            return results
            
        except Exception as e:
            self.logger.error(f"Generation pipeline failed: {e}")
            raise
    
    async def run_analysis_only(self, results_file: str = None) -> List[Dict[str, Any]]:
        """Run only performance analysis on existing results."""
        self.logger.info("Starting analysis-only pipeline")
        
        try:
            if results_file:
                # Load specific results file
                with open(results_file, 'r') as f:
                    results = json.load(f)
                alphas = results.get('alphas', [])
            else:
                # Find latest results file
                import glob
                result_files = glob.glob("*_results_*.json")
                if not result_files:
                    raise ValueError("No results files found")
                
                latest_file = max(result_files, key=os.path.getctime)
                self.logger.info(f"Using latest results file: {latest_file}")
                
                with open(latest_file, 'r') as f:
                    results = json.load(f)
                alphas = results.get('alphas', [])
            
            if not alphas:
                raise ValueError("No alphas found in results")
            
            # Run dashboard analysis
            await self.dashboard.generate_performance_report(alphas)
            
            # Generate web dashboard if configured
            if self.config.get('dashboard', {}).get('enable_web', False):
                await self.dashboard.start_web_dashboard(alphas)
            
            self.logger.info("Analysis completed successfully")
            return alphas
            
        except Exception as e:
            self.logger.error(f"Analysis pipeline failed: {e}")
            raise
    
    async def run_monitoring_mode(self, check_interval: int = 3600):
        """Run continuous monitoring mode."""
        self.logger.info(f"Starting monitoring mode (check every {check_interval}s)")
        
        try:
            while True:
                self.logger.info("Running monitoring cycle...")
                
                # Check operator updates
                if hasattr(self.alpha_generator, 'check_operator_updates'):
                    updates = await self.alpha_generator.check_operator_updates()
                    if updates:
                        self.logger.info(f"Operator updates detected: {updates}")
                
                # Check system health
                health_status = await self._check_system_health()
                self.logger.info(f"System health: {health_status}")
                
                # Sleep until next check
                await asyncio.sleep(check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Monitoring stopped by user")
        except Exception as e:
            self.logger.error(f"Monitoring failed: {e}")
            raise
    
    async def _check_system_health(self) -> Dict[str, Any]:
        """Check system health status."""
        health = {
            "timestamp": datetime.now().isoformat(),
            "wqb_connection": False,
            "openai_connection": False,
            "memory_usage": 0,
            "disk_space": 0
        }
        
        try:
            # Check WQB connection
            if hasattr(self.alpha_generator, 'test_wqb_connection'):
                health["wqb_connection"] = await self.alpha_generator.test_wqb_connection()
            
            # Check OpenAI connection
            if hasattr(self.alpha_generator, 'test_openai_connection'):
                health["openai_connection"] = await self.alpha_generator.test_openai_connection()
            
            # Check system resources
            try:
                import psutil
                health["memory_usage"] = psutil.virtual_memory().percent
                health["disk_space"] = psutil.disk_usage('.').percent
            except ImportError:
                self.logger.warning("psutil not available for system monitoring")
            
        except Exception as e:
            self.logger.warning(f"Health check error: {e}")
        
        return health
    
    def cleanup(self):
        """Cleanup resources."""
        self.logger.info("Cleaning up system resources...")
        
        try:
            # Close dashboard
            if hasattr(self.dashboard, 'cleanup'):
                self.dashboard.cleanup()
            
            # Close web dashboard
            if self.web_dashboard and hasattr(self.web_dashboard, 'cleanup'):
                self.web_dashboard.cleanup()
            
            # Close generators
            if hasattr(self.alpha_generator, 'cleanup'):
                self.alpha_generator.cleanup()
            
            self.logger.info("Cleanup completed")
            
        except Exception as e:
            self.logger.error(f"Cleanup error: {e}")


def create_sample_config():
    """Create a sample configuration file."""
    sample_config = {
        "wqb": {
            "email": "your_email@example.com",
            "password": "your_password",
            "use_dynamic_whitelist": True,
            "cache_operators": True,
            "cache_ttl": 3600
        },
        "openai": {
            "api_key": "your_openai_api_key",
            "model": "gpt-4",
            "max_tokens": 2000,
            "temperature": 0.7
        },
        "generation": {
            "batch_size": 10,
            "max_retries": 3,
            "timeout": 300,
            "themes": ["momentum", "mean_reversion", "volatility", "volume", "value"]
        },
        "backtesting": {
            "default_lookback": 252,
            "min_sharpe": 0.5,
            "max_turnover": 2.0,
            "concurrent_limit": 5,
            "timeout": 600
        },
        "filtering": {
            "similarity_threshold": 0.85,
            "min_fitness": 0.1,
            "remove_duplicates": True,
            "validate_syntax": True
        },
        "dashboard": {
            "enable_web": False,
            "port": 8501,
            "auto_refresh": True,
            "refresh_interval": 30
        },
        "logging": {
            "level": "INFO",
            "file": "alpha_system.log",
            "max_size_mb": 10,
            "backup_count": 5
        },
        "storage": {
            "results_dir": "results",
            "backup_results": True,
            "compress_old_results": True
        }
    }
    
    with open('config_sample.json', 'w') as f:
        json.dump(sample_config, f, indent=2)
    
    print("Sample configuration created: config_sample.json")
    print("Please copy to config.json and update with your credentials.")


async def main():
    """Main entry point for the alpha generation system."""
    import argparse
    
    parser = argparse.ArgumentParser(description="WorldQuant BRAIN Alpha Generation System")
    parser.add_argument('--config', default='config.json', help='Configuration file path')
    parser.add_argument('--mode', choices=['full', 'generation', 'backtest', 'analysis', 'monitor'], 
                       default='full', help='Pipeline mode')
    parser.add_argument('--n-alphas', type=int, default=50, help='Number of alphas to generate')
    parser.add_argument('--region', default='USA', help='Region for alpha generation')
    parser.add_argument('--input-file', help='Input file for backtest mode')
    parser.add_argument('--results-file', help='Results file for analysis mode')
    parser.add_argument('--create-config', action='store_true', help='Create sample configuration')
    parser.add_argument('--monitor-interval', type=int, default=3600, 
                       help='Monitoring check interval in seconds')
    
    args = parser.parse_args()
    
    if args.create_config:
        create_sample_config()
        return
    
    try:
        # Initialize system
        system = AlphaSystemPipeline(config_file=args.config)
        
        # Run based on mode
        if args.mode == 'full':
            results = await system.run_full_pipeline(
                n_alphas=args.n_alphas,
                region=args.region
            )
            print(f"\n🎉 Pipeline completed successfully!")
            print(f"Generated: {results['total_generated']} alphas")
            print(f"Backtested: {results['total_backtested']} alphas")
            print(f"Best Sharpe: {results['best_sharpe']:.3f}")
            
        elif args.mode == 'generation':
            results = await system.run_generation_only(
                n_alphas=args.n_alphas,
                region=args.region
            )
            print(f"\n✅ Generation completed!")
            print(f"Generated: {results['total_generated']} alphas")
            print(f"Filtered: {results['total_filtered']} alphas")
            
        elif args.mode == 'backtest':
            results = await system.run_backtest_only(
                input_file=args.input_file,
                region=args.region
            )
            print(f"\n✅ Backtesting completed!")
            print(f"Backtested: {results['total_backtested']} alphas")
            print(f"Best Sharpe: {results['best_sharpe']:.3f}")
            
        elif args.mode == 'analysis':
            alphas = await system.run_analysis_only(
                results_file=args.results_file
            )
            print(f"\n📊 Analysis completed for {len(alphas)} alphas!")
            
        elif args.mode == 'monitor':
            await system.run_monitoring_mode(
                check_interval=args.monitor_interval
            )
        
        # Cleanup
        system.cleanup()
        
    except KeyboardInterrupt:
        print("\n⏹️ Process interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    # Set up event loop policy for Windows
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    exit_code = asyncio.run(main())
    sys.exit(exit_code)