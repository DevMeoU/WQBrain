import os
import json
import asyncio
import time
from pathlib import Path

# Standardized path setup
import sys
from pathlib import Path

# Add src to path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from utils.path_setup import standard_setup
standard_setup()

from alpha_generator.engines.improved_alpha_engine import ImprovedAlphaEngine, generate_performance_optimized_alphas
from alpha_generator.utils.logger import get_logger
from alpha_generator.workflows.alpha_submitter import simsend

logger = get_logger(__name__)

class PerformanceOptimizedWorkflow:
    """
    Automated workflow for performance-optimized alpha generation that addresses
    the key issues identified in backtesting:
    - Sharpe ratio ≥ 1.25
    - Fitness ≥ 1.0
    - Turnover ≤ 70%
    - Reduced position concentration
    
    This workflow uses the ImprovedAlphaEngine to generate alphas with:
    1. Multi-factor combination with balanced weighting
    2. Extended time windows for stability (60-120 days)
    3. Multi-layer smoothing to reduce turnover
    4. Proper risk controls (winsorization, scaling, neutralization)
    5. Hybrid combinations from different alpha groups
    """
    
    def __init__(self, config_path: str = None):
        self.config = self._load_config(config_path)
        
        # Initialize the improved generator
        use_dynamic_whitelist = self.config.get("generation", {}).get("use_dynamic_whitelist", True)
        self.generator = ImprovedAlphaEngine(use_dynamic_whitelist=use_dynamic_whitelist)
        
        self.output_dir = self._setup_output_directory()
        
    def _load_config(self, config_path: str = None) -> dict:
        """Load configuration for performance-optimized alpha generation."""
        
        default_config = {
            "generation": {
                "strategies_per_batch": 15,
                "regions": ["USA"],
                "hybridization_rate": 0.4,
                "batch_interval_minutes": 60,
                "max_daily_batches": 8,
                "use_dynamic_whitelist": True
            },
            "validation": {
                "min_success_rate": 0.85,
                "min_expected_sharpe": 1.25,
                "max_expected_turnover": 70.0,
                "skip_invalid_strategies": True,
                "require_manual_review": False
            },
            "output": {
                "save_intermediate_results": True,
                "auto_submit_to_simulation": True,
                "archive_old_results": True,
                "max_archive_days": 30
            },
            "strategy_focus": {
                "concepts": ["momentum", "mean_reversion", "volatility", "liquidity", "value", "quality"],
                "prefer_hybrid": True
            }
        }
        
        if config_path and Path(config_path).exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    # Merge user config with defaults
                    self._deep_update(default_config, user_config)
            except Exception as e:
                logger.warning(f"Failed to load config from {config_path}: {e}")
        
        return default_config
    
    def _deep_update(self, base_dict: dict, update_dict: dict):
        """Deep update of nested dictionaries."""
        for key, value in update_dict.items():
            if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                self._deep_update(base_dict[key], value)
            else:
                base_dict[key] = value
    
    def _setup_output_directory(self) -> Path:
        """Setup output directory structure."""
        
        project_root = Path(__file__).parents[3]
        output_dir = project_root / "src" / "alpha_generator" / "generated_strategies"
        output_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        (output_dir / "daily").mkdir(exist_ok=True)
        (output_dir / "archive").mkdir(exist_ok=True)
        (output_dir / "simulation_ready").mkdir(exist_ok=True)
        
        return output_dir
    
    def generate_performance_optimized_batch(self, region: str = "USA") -> dict:
        """Generate a batch of performance-optimized alpha strategies."""
        
        timestamp = int(time.time())
        date_str = time.strftime("%Y%m%d", time.localtime(timestamp))
        
        logger.info(f"Starting performance-optimized alpha generation batch for {region}")
        
        # Determine batch size and hybridization rate
        batch_size = self.config["generation"]["strategies_per_batch"]
        hybridization_rate = self.config["generation"]["hybridization_rate"]
        
        # Adjust hybridization rate based on preference
        if self.config["strategy_focus"]["prefer_hybrid"]:
            hybridization_rate = max(hybridization_rate, 0.5)
        
        try:
            # Generate performance-optimized strategies
            strategies = self.generator.generate_improved_alphas(
                n_strategies=batch_size,
                region=region,
                hybridization_rate=hybridization_rate
            )
            
            # Validate batch quality with performance metrics
            validation_result = self._validate_performance_batch(strategies)
            
            # Save batch results
            batch_info = {
                "timestamp": timestamp,
                "date": date_str,
                "region": region,
                "batch_size": batch_size,
                "hybridization_rate": hybridization_rate,
                "validation": validation_result,
                "strategies": strategies
            }
            
            # Save to daily directory
            daily_file = self.output_dir / "daily" / f"perf_optimized_batch_{date_str}_{region}_{timestamp}.json"
            with open(daily_file, 'w', encoding='utf-8') as f:
                json.dump(batch_info, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved performance-optimized batch to {daily_file}")
            
            # Prepare simulation-ready strategies
            if self.config["output"]["auto_submit_to_simulation"]:
                self._prepare_for_simulation(strategies, region, timestamp)
            
            return batch_info
            
        except Exception as e:
            logger.error(f"Failed to generate performance-optimized batch: {e}")
            raise
    
    def _validate_performance_batch(self, strategies: list) -> dict:
        """Validate the quality of a performance-optimized batch."""
        
        total_strategies = len(strategies)
        valid_strategies = sum(1 for s in strategies if s.get("metadata", {}).get("validation", {}).get("syntax_ok", False))
        
        # Count hybrid strategies
        hybrid_strategies = 0
        for s in strategies:
            gen_info = s.get("generation_info", {})
            if gen_info.get("type") in ["improved_hybrid", "advanced_hybrid"]:
                hybrid_strategies += 1
        
        success_rate = valid_strategies / total_strategies if total_strategies > 0 else 0
        min_required_rate = self.config["validation"]["min_success_rate"]
        
        # Performance metrics validation
        sharpe_compliant = 0
        turnover_compliant = 0
        fitness_compliant = 0
        
        for strategy in strategies:
            metadata = strategy.get("metadata", {})
            projections = metadata.get("performance_projections", {})
            
            expected_sharpe = projections.get("expected_sharpe", 0)
            expected_turnover = projections.get("expected_turnover", 100)
            expected_fitness = projections.get("expected_fitness", 0)
            
            if expected_sharpe >= self.config["validation"]["min_expected_sharpe"]:
                sharpe_compliant += 1
                
            if expected_turnover <= self.config["validation"]["max_expected_turnover"]:
                turnover_compliant += 1
                
            # Assuming fitness >= 1.0 is good, using expected_fitness > 1.0 as threshold
            if expected_fitness >= 1.0:
                fitness_compliant += 1
        
        validation_result = {
            "total_strategies": total_strategies,
            "valid_strategies": valid_strategies,
            "invalid_strategies": total_strategies - valid_strategies,
            "hybrid_strategies": hybrid_strategies,
            "success_rate": success_rate,
            "meets_quality_threshold": success_rate >= min_required_rate,
            "quality_score": self._calculate_performance_quality_score(strategies),
            "performance_metrics": {
                "sharpe_compliant": sharpe_compliant,
                "turnover_compliant": turnover_compliant,
                "fitness_compliant": fitness_compliant,
                "sharpe_compliance_rate": sharpe_compliant / total_strategies if total_strategies > 0 else 0,
                "turnover_compliance_rate": turnover_compliant / total_strategies if total_strategies > 0 else 0,
                "fitness_compliance_rate": fitness_compliant / total_strategies if total_strategies > 0 else 0
            }
        }
        
        if not validation_result["meets_quality_threshold"]:
            logger.warning(f"Batch quality below threshold: {success_rate:.1%} < {min_required_rate:.1%}")
        
        # Log performance compliance
        perf_metrics = validation_result["performance_metrics"]
        logger.info(f"Performance Compliance - Sharpe: {perf_metrics['sharpe_compliance_rate']:.1%}, "
                   f"Turnover: {perf_metrics['turnover_compliance_rate']:.1%}, "
                   f"Fitness: {perf_metrics['fitness_compliance_rate']:.1%}")
        
        return validation_result
    
    def _calculate_performance_quality_score(self, strategies: list) -> float:
        """Calculate an overall quality score for the performance-optimized batch."""
        
        if not strategies:
            return 0.0
        
        # Factors for quality scoring
        validity_score = sum(1 for s in strategies if s.get("metadata", {}).get("validation", {}).get("syntax_ok", False)) / len(strategies)
        
        # Performance projection scoring
        total_sharpe = 0
        total_fitness = 0
        total_turnover = 0
        
        for strategy in strategies:
            metadata = strategy.get("metadata", {})
            projections = metadata.get("performance_projections", {})
            
            expected_sharpe = projections.get("expected_sharpe", 0)
            expected_fitness = projections.get("expected_fitness", 0)
            expected_turnover = projections.get("expected_turnover", 100)
            
            # Normalize scores (Sharpe 1.25+ is good, Turnover 70- is good, Fitness 1.0+ is good)
            normalized_sharpe = min(expected_sharpe / 2.0, 1.0)  # Assuming max Sharpe of 2.0
            normalized_fitness = min(expected_fitness / 2.0, 1.0)  # Assuming max Fitness of 2.0
            normalized_turnover = max(1.0 - (expected_turnover / 100.0), 0.0)  # Lower turnover is better
            
            total_sharpe += normalized_sharpe
            total_fitness += normalized_fitness
            total_turnover += normalized_turnover
        
        avg_sharpe_score = total_sharpe / len(strategies) if strategies else 0
        avg_fitness_score = total_fitness / len(strategies) if strategies else 0
        avg_turnover_score = total_turnover / len(strategies) if strategies else 0
        
        # Weighted combination: 40% validity, 25% Sharpe, 25% Fitness, 10% Turnover
        quality_score = (
            0.4 * validity_score +
            0.25 * avg_sharpe_score +
            0.25 * avg_fitness_score +
            0.1 * avg_turnover_score
        )
        
        return quality_score
    
    def _prepare_for_simulation(self, strategies: list, region: str, timestamp: int):
        """Prepare strategies for simulation submission."""
        
        sim_ready_dir = self.output_dir / "simulation_ready"
        
        # Create simulation-ready format
        sim_strategies = []
        for strategy in strategies:
            sim_strategy = {
                "expression": strategy["fast_expression"],
                "metadata": strategy["metadata"],
                "natural_language": strategy["natural_spec"],
                "region": region,
                "timestamp": timestamp
            }
            sim_strategies.append(sim_strategy)
        
        # Save to simulation ready directory
        sim_file = sim_ready_dir / f"sim_ready_{region}_{timestamp}.json"
        with open(sim_file, 'w', encoding='utf-8') as f:
            json.dump(sim_strategies, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Prepared {len(sim_strategies)} strategies for simulation in {sim_file}")
        
        # Submit to simulation if configured
        if self.config["output"]["auto_submit_to_simulation"]:
            try:
                asyncio.run(self._submit_to_simulation(sim_file))
            except Exception as e:
                logger.error(f"Failed to submit to simulation: {e}")
    
    async def _submit_to_simulation(self, sim_file_path: Path):
        """Submit strategies to simulation engine."""
        
        try:
            # This would typically call the actual simulation submission
            # For now, we'll just log that it would be submitted
            logger.info(f"Submitting strategies from {sim_file_path} to simulation engine")
            
            # In a real implementation, this would call:
            # await simsend(str(sim_file_path))
            
        except Exception as e:
            logger.error(f"Failed to submit to simulation: {e}")

def run_performance_optimized_generation(config_path: str = None, region: str = "USA"):
    """
    Run the performance-optimized alpha generation workflow.
    
    Args:
        config_path: Path to configuration file
        region: Market region to generate alphas for
    """
    
    workflow = PerformanceOptimizedWorkflow(config_path)
    
    logger.info("Starting performance-optimized alpha generation workflow")
    
    try:
        batch_result = workflow.generate_performance_optimized_batch(region)
        
        logger.info("Performance-optimized alpha generation completed successfully")
        logger.info(f"Generated {batch_result['validation']['total_strategies']} strategies")
        logger.info(f"Quality score: {batch_result['validation']['quality_score']:.2f}")
        
        perf_metrics = batch_result['validation']['performance_metrics']
        logger.info(f"Performance Compliance - Sharpe: {perf_metrics['sharpe_compliance_rate']:.1%}, "
                   f"Turnover: {perf_metrics['turnover_compliance_rate']:.1%}, "
                   f"Fitness: {perf_metrics['fitness_compliance_rate']:.1%}")
        
        return batch_result
        
    except Exception as e:
        logger.error(f"Performance-optimized alpha generation failed: {e}")
        raise

# Convenience function for direct use
def generate_optimized_alphas(n_strategies: int = 15, region: str = "USA", 
                            hybridization_rate: float = 0.4) -> list:
    """
    Direct function to generate performance-optimized alphas.
    
    Args:
        n_strategies: Number of strategies to generate
        region: Market region
        hybridization_rate: Percentage of hybrid strategies
        
    Returns:
        List of optimized alpha strategies
    """
    return generate_performance_optimized_alphas(n_strategies, region, hybridization_rate)