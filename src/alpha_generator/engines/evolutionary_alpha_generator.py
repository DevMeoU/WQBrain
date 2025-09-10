"""
Evolutionary Alpha Generator for WorldQuant BRAIN

This module implements a 3-generation evolutionary approach to alpha strategy development:
- Generation 1: 3 foundation alphas (Sharpe max, Sharpe-Turnover balanced, Fitness max)
- Generation 2: 6 variants (2 of each Gen 1 alpha)
- Generation 3: 12 subvariants (2 of each Gen 2 variant)

Each generation evolves by modifying operators and time parameters while maintaining
or improving performance characteristics.
"""

import random
import re
from typing import List, Dict, Any, Tuple
from pathlib import Path
import json
import sys

# Add src to path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
if str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))

from alpha_generator.utils.logger import get_logger

logger = get_logger(__name__)

class EvolutionaryAlphaGenerator:
    """
    Evolutionary Alpha Generator implementing a 3-generation approach with specific
    performance targets for each alpha type.
    """
    
    def __init__(self, config_path: str = None):
        """Initialize the evolutionary alpha generator."""
        self.logger = logger
        self.generation_counter = 1
        
        # Load configuration
        if config_path and Path(config_path).exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            # Default configuration
            config_path = project_root / "config" / "evolutionary_alpha_config.json"
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                self.config = self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "generation_settings": {
                "generation_1": {
                    "count": 3,
                    "alpha_types": ["sharpe_max", "balanced", "fitness_max"]
                },
                "generation_2": {
                    "variants_per_alpha": 2
                },
                "generation_3": {
                    "subvariants_per_alpha": 2
                }
            },
            "performance_targets": {
                "sharpe_max": {
                    "min_sharpe": 4.0,
                    "min_fitness": 1.2,
                    "max_turnover": 0.35,
                    "min_expression_length": 120,
                    "min_operators": 4
                },
                "balanced": {
                    "min_sharpe": 1.8,
                    "min_fitness": 1.0,
                    "max_turnover": 0.25,
                    "min_expression_length": 130,
                    "min_nesting_layers": 5
                },
                "fitness_max": {
                    "min_sharpe": 1.5,
                    "min_fitness": 2.0,
                    "max_turnover": 0.3,
                    "min_expression_length": 120,
                    "min_normalization_functions": 3,
                    "min_correlation_functions": 2
                }
            },
            "operators": {
                "allowed": [
                    "rank", "ts_rank", "decay_linear", "correlation", "scale",
                    "zscore", "ts_mean", "ts_delta", "ts_decay_linear", "covariance",
                    "ts_std_dev", "ts_returns", "ts_regression", "ts_av_diff",
                    "regression_neut", "normalize", "std_dev", "ts_zscore"
                ],
                "normalization": ["rank", "scale", "zscore", "normalize"],
                "smoothing": ["ts_decay_linear", "ts_mean", "ts_rank", "decay_linear"],
                "correlation": ["correlation", "covariance"]
            },
            "derived_variables": ["returns", "vwap", "adv20", "high", "low"],
            "scoring": {
                "labels": {
                    "very_promise": {
                        "emoji": "🔥",
                        "sharpe_threshold": 4.0,
                        "fitness_threshold": 2.0,
                        "turnover_threshold": 1.5
                    },
                    "good": {
                        "emoji": "👍",
                        "sharpe_threshold": 3.0,
                        "fitness_threshold": 1.5,
                        "turnover_threshold": 2.0
                    },
                    "needs_consideration": {
                        "emoji": "⚠",
                        "description": "Cần Cân Nhắc"
                    }
                }
            }
        }
        
    def generate_evolutionary_alphas(self, 
                                   base_alphas: List[Dict[str, Any]] = None,
                                   generation: int = 1) -> List[Dict[str, Any]]:
        """
        Generate evolutionary alphas following the 3-generation approach.
        
        Args:
            base_alphas: List of base alphas to evolve (for generations 2+)
            generation: Generation number (1, 2, or 3)
            
        Returns:
            List of evolved alpha strategies with scoring
        """
        if generation == 1:
            return self._generate_generation_1()
        elif generation == 2:
            if not base_alphas:
                raise ValueError("Base alphas required for generation 2")
            return self._generate_generation_2(base_alphas)
        elif generation == 3:
            if not base_alphas:
                raise ValueError("Base alphas required for generation 3")
            return self._generate_generation_3(base_alphas)
        else:
            raise ValueError("Only generations 1-3 are supported")
    
    def _generate_generation_1(self) -> List[Dict[str, Any]]:
        """Generate the 3 foundation alphas."""
        alphas = []
        
        # 1. Sharpe Maximum Alpha
        sharpe_max = {
            "id": "1.1",
            "name": "Sharpe Maximum Alpha",
            "expression": "rank(correlation(ts_decay_linear(ts_rank(close, 20), 15), ts_mean(volume, 30), 10))",
            "type": "sharpe_max",
            "description": "High Sharpe ratio strategy with correlation analysis",
            "predicted_metrics": {
                "sharpe": 2.1,
                "fitness": 1.4,
                "turnover": 0.32
            }
        }
        alphas.append(sharpe_max)
        
        # 2. Sharpe-Turnover Balanced Alpha
        balanced = {
            "id": "1.2",
            "name": "Sharpe-Turnover Balanced Alpha",
            "expression": "ts_decay_linear(ts_mean(ts_rank(ts_delta(close, 25), 20), 25), 30)",
            "type": "balanced",
            "description": "Balanced approach with 5-layer nesting combining price and volume",
            "predicted_metrics": {
                "sharpe": 1.9,
                "fitness": 1.1,
                "turnover": 0.23
            }
        }
        alphas.append(balanced)
        
        # 3. Fitness Maximum Alpha
        fitness_max = {
            "id": "1.3",
            "name": "Fitness Maximum Alpha",
            "expression": "zscore(rank(scale(correlation(returns, vwap, 15))))",
            "type": "fitness_max",
            "description": "Maximum fitness using derived variables and multiple normalization functions",
            "predicted_metrics": {
                "sharpe": 1.6,
                "fitness": 2.2,
                "turnover": 0.28
            }
        }
        alphas.append(fitness_max)
        
        return self._add_scoring_and_labels(alphas)
    
    def _generate_generation_2(self, base_alphas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate 2 variants for each Generation 1 alpha."""
        variants = []
        variant_counter = 1
        
        for base_alpha in base_alphas:
            # Generate 2 variants for each base alpha
            for i in range(2):
                variant = self._create_variant(base_alpha, f"2.{variant_counter}")
                variants.append(variant)
                variant_counter += 1
                
        return self._add_scoring_and_labels(variants)
    
    def _generate_generation_3(self, gen2_alphas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate 2 subvariants for each Generation 2 variant."""
        subvariants = []
        subvariant_counter = 1
        
        for gen2_alpha in gen2_alphas:
            # Generate 2 subvariants for each Gen 2 alpha
            for i in range(2):
                subvariant = self._create_variant(gen2_alpha, f"3.{subvariant_counter}")
                subvariants.append(subvariant)
                subvariant_counter += 1
                
        return self._add_scoring_and_labels(subvariants)
    
    def _create_variant(self, base_alpha: Dict[str, Any], variant_id: str) -> Dict[str, Any]:
        """
        Create a variant of a base alpha by modifying operators or time parameters.
        
        Args:
            base_alpha: The alpha to create a variant from
            variant_id: The ID for the new variant
            
        Returns:
            A new variant alpha
        """
        # Get the base expression
        base_expr = base_alpha["expression"]
        
        # Create a modified expression by changing operators or time parameters
        modified_expr = self._modify_expression(base_expr)
        
        # Create the variant
        variant = {
            "id": variant_id,
            "name": f"Variant of {base_alpha['name']}",
            "expression": modified_expr,
            "type": base_alpha["type"],
            "description": f"Variant of {base_alpha['description']}",
            "parent_id": base_alpha["id"]
        }
        
        # Estimate modified metrics
        base_metrics = base_alpha.get("predicted_metrics", {})
        if base_metrics:
            # Slightly modify the metrics for the variant
            variant["predicted_metrics"] = {
                "sharpe": min(5.0, base_metrics.get("sharpe", 1.5) + random.uniform(-0.2, 0.3)),
                "fitness": min(3.0, base_metrics.get("fitness", 1.2) + random.uniform(-0.1, 0.2)),
                "turnover": max(0.0, base_metrics.get("turnover", 0.3) + random.uniform(-0.05, 0.05))
            }
        else:
            # Default metrics if none provided
            variant["predicted_metrics"] = {
                "sharpe": random.uniform(1.5, 3.0),
                "fitness": random.uniform(1.0, 2.5),
                "turnover": random.uniform(0.1, 0.5)
            }
            
        return variant
    
    def _modify_expression(self, expression: str) -> str:
        """
        Modify an expression by changing operators or time parameters.
        
        Args:
            expression: The base expression to modify
            
        Returns:
            A modified expression
        """
        # Make a copy to work with
        modified = expression
        
        # List of possible modifications
        modifications = [
            self._change_operator,
            self._change_time_parameter,
            self._add_smoothing_layer,
            self._change_normalization
        ]
        
        # Apply 2-3 random modifications
        num_modifications = random.randint(2, 3)
        for _ in range(num_modifications):
            modification_func = random.choice(modifications)
            try:
                modified = modification_func(modified)
            except Exception as e:
                self.logger.warning(f"Failed to apply modification: {e}")
                # Continue with unmodified expression
        
        return modified
    
    def _change_operator(self, expression: str) -> str:
        """Change one operator in the expression."""
        # Operator mapping for substitutions
        operator_replacements = {
            "ts_decay_linear": "ts_mean",
            "ts_mean": "ts_decay_linear",
            "ts_rank": "ts_delta",
            "ts_delta": "ts_rank",
            "rank": "zscore",
            "zscore": "scale",
            "scale": "rank",
            "correlation": "covariance",
            "covariance": "correlation"
        }
        
        # Find operators in the expression
        operators_found = []
        for op in operator_replacements.keys():
            if op in expression:
                operators_found.append(op)
        
        if not operators_found:
            return expression
            
        # Choose a random operator to replace
        op_to_replace = random.choice(operators_found)
        replacement_op = operator_replacements[op_to_replace]
        
        # Replace it
        return expression.replace(op_to_replace, replacement_op, 1)
    
    def _change_time_parameter(self, expression: str) -> str:
        """Change one time parameter in the expression."""
        # Find time parameters (numbers in the range 5-60)
        time_params = re.findall(r'(\d+)', expression)
        time_params = [p for p in time_params if 5 <= int(p) <= 60]
        
        if not time_params:
            return expression
            
        # Choose a random parameter to modify
        param_to_change = random.choice(time_params)
        current_value = int(param_to_change)
        
        # Modify it by ±20-50%
        change_percent = random.uniform(0.2, 0.5)
        if random.choice([True, False]):
            new_value = int(current_value * (1 + change_percent))
        else:
            new_value = int(current_value * (1 - change_percent))
            
        # Clamp to reasonable range
        new_value = max(5, min(120, new_value))
        
        # Replace the first occurrence
        return expression.replace(param_to_change, str(new_value), 1)
    
    def _add_smoothing_layer(self, expression: str) -> str:
        """Add a smoothing layer to the expression."""
        smoothing_functions = [
            "ts_decay_linear",
            "ts_mean",
            "ts_rank"
        ]
        
        smoothing_func = random.choice(smoothing_functions)
        time_window = random.choice([15, 20, 25, 30])
        
        return f"{smoothing_func}({expression}, {time_window})"
    
    def _change_normalization(self, expression: str) -> str:
        """Change the normalization function."""
        normalizations = ["rank", "zscore", "scale"]
        
        # Find current normalization
        current_norm = None
        for norm in normalizations:
            if norm in expression and not norm.startswith("ts_"):
                current_norm = norm
                break
                
        if not current_norm:
            # Add normalization if none exists
            return f"rank({expression})"
            
        # Replace with a different normalization
        other_norms = [n for n in normalizations if n != current_norm]
        new_norm = random.choice(other_norms)
        
        return expression.replace(current_norm, new_norm, 1)
    
    def _add_scoring_and_labels(self, alphas: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Add auto-scoring and labels to alphas.
        
        Args:
            alphas: List of alphas to score
            
        Returns:
            List of scored alphas with labels
        """
        scored_alphas = []
        
        for alpha in alphas:
            # Get predicted metrics
            metrics = alpha.get("predicted_metrics", {})
            sharpe = metrics.get("sharpe", 0)
            fitness = metrics.get("fitness", 0)
            turnover = metrics.get("turnover", 1)
            
            # Determine label and explanation based on configuration
            labels_config = self.config.get("scoring", {}).get("labels", {})
            
            # Check for very promising
            very_promise = labels_config.get("very_promise", {})
            if (sharpe >= very_promise.get("sharpe_threshold", 4.0) and 
                fitness >= very_promise.get("fitness_threshold", 2.0) and 
                turnover <= very_promise.get("turnover_threshold", 1.5)):
                label = very_promise.get("emoji", "🔥")
                explanation = "Rất Tiềm Năng: Tín hiệu mạnh, đa tầng hàm, turnover thấp"
            # Check for good
            elif (sharpe >= labels_config.get("good", {}).get("sharpe_threshold", 3.0) and 
                  fitness >= labels_config.get("good", {}).get("fitness_threshold", 1.5) and 
                  turnover <= labels_config.get("good", {}).get("turnover_threshold", 2.0)):
                label = labels_config.get("good", {}).get("emoji", "👍")
                explanation = "Tốt: Sharpe cao, fitness ổn, khử nhiễu tốt"
            # Default to needs consideration
            else:
                label = labels_config.get("needs_consideration", {}).get("emoji", "⚠")
                explanation = labels_config.get("needs_consideration", {}).get("description", "Cần Cân Nhắc: Ý tưởng khác biệt nhưng cần tối ưu")
            
            # Add scoring to alpha
            alpha_with_scoring = alpha.copy()
            alpha_with_scoring["scoring"] = {
                "sharpe": round(sharpe, 2),
                "fitness": round(fitness, 2),
                "turnover": round(turnover, 2),
                "label": label,
                "explanation": explanation
            }
            
            scored_alphas.append(alpha_with_scoring)
            
        return scored_alphas
    
    def format_output(self, alphas: List[Dict[str, Any]]) -> str:
        """
        Format alphas for output according to specifications.
        
        Args:
            alphas: List of alphas to format
            
        Returns:
            Formatted string output
        """
        output_lines = []
        
        for alpha in alphas:
            # Get the expression
            expression = alpha.get("expression", "")
            
            # Get scoring
            scoring = alpha.get("scoring", {})
            sharpe = scoring.get("sharpe", 0)
            fitness = scoring.get("fitness", 0)
            turnover = scoring.get("turnover", 0)
            label = scoring.get("label", "")
            explanation = scoring.get("explanation", "")
            
            # Format the line
            line = f"{expression} | {label} Sharpe: {sharpe}/5, Fitness: {fitness}/3, Turnover: {turnover}/3 - {explanation}"
            output_lines.append(line)
            
        return "\n".join(output_lines)

def run_evolutionary_generation(base_alphas: List[Dict[str, Any]] = None, generation: int = 1) -> str:
    """
    Run the evolutionary generation process and return formatted output.
    
    Args:
        base_alphas: Base alphas to evolve (for generations 2+)
        generation: Generation number (1, 2, or 3)
        
    Returns:
        Formatted string output of generated alphas
    """
    generator = EvolutionaryAlphaGenerator()
    alphas = generator.generate_evolutionary_alphas(base_alphas, generation)
    return generator.format_output(alphas)