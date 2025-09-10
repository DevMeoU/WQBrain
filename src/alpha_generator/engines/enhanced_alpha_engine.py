import os
import json
import random
import re
from typing import List, Dict, Any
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

from alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine

class EnhancedAlphaEngine(AlphaGenerationEngine):
    """Enhanced alpha generation with sophisticated financial concepts."""
    
    def __init__(self):
        super().__init__()
        self.advanced_concepts = self._load_advanced_concepts()
        self.expression_templates = self._load_expression_templates()
        
    def _load_advanced_concepts(self) -> Dict[str, Dict[str, Any]]:
        """Load advanced financial concepts with sophisticated parameters."""
        return {
            "momentum": {
                "subconcepts": {
                    "price_momentum": {"windows": [5, 10, 20], "operators": ["ts_delta", "ts_rank"]},
                    "volume_momentum": {"windows": [10, 20], "operators": ["ts_sum", "rank"]},
                    "cross_momentum": {"windows": [5, 20], "operators": ["ts_regression", "corr"]}
                },
                "field_types": ["price", "volume"]
            },
            "mean_reversion": {
                "subconcepts": {
                    "price_reversion": {"windows": [10, 20, 40], "operators": ["ts_zscore", "zscore"]},
                    "volume_reversion": {"windows": [5, 15], "operators": ["ts_percentage", "rank"]},
                    "volatility_reversion": {"windows": [20, 60], "operators": ["ts_std_dev", "rank"]}
                },
                "field_types": ["price", "volume"]
            },
            "volatility": {
                "subconcepts": {
                    "realized_vol": {"windows": [5, 10, 20], "operators": ["ts_std_dev", "ts_rank"]},
                    "vol_clustering": {"windows": [20, 40], "operators": ["ts_entropy", "rank"]},
                    "vol_breakout": {"windows": [10, 30], "operators": ["ts_max", "ts_min"]}
                },
                "field_types": ["price"]
            },
            "liquidity": {
                "subconcepts": {
                    "volume_profile": {"windows": [5, 20], "operators": ["ts_sum", "rank"]},
                    "flow_analysis": {"windows": [10, 60], "operators": ["ts_decay_linear", "rank"]}
                },
                "field_types": ["volume", "price"]
            }
        }
    
    def _load_expression_templates(self) -> Dict[str, List[str]]:
        """Load sophisticated expression templates."""
        return {
            "single_factor": [
                "rank(ts_delta({field}, {window}))",
                "zscore(ts_std_dev({field}, {window}))",
                "ts_rank({field}, {window})"
            ],
            "two_factor": [
                "add(multiply(rank({field1}), {w1}), multiply(rank({field2}), {w2}))",
                "subtract(rank({field1}), rank({field2}))",
                "multiply(sign(ts_delta({field1}, {w1})), rank(ts_zscore({field2}, {w2})))"
            ],
            "volatility_adjusted": [
                "divide(ts_delta({field}, {window}), add(ts_std_dev({field}, {vol_window}), 0.01))",
                "multiply(rank({field}), sigmoid(subtract(1, ts_std_dev({field}, {window}))))"
            ],
            "regime_aware": [
                "trade_when(ts_std_dev({field}, {window}) > ts_percentage(ts_std_dev({field}, {window}), {regime_window}, 0.8), {high_vol_signal}, {low_vol_signal})"
            ]
        }
    
    def generate_sophisticated_alpha(self, concept: str, region: str = "USA", 
                                   complexity: str = "medium") -> Dict[str, Any]:
        """Generate sophisticated alpha with advanced concepts."""
        
        if concept not in self.advanced_concepts:
            concept = random.choice(list(self.advanced_concepts.keys()))
        
        concept_data = self.advanced_concepts[concept]
        subconcept = random.choice(list(concept_data["subconcepts"].keys()))
        subconcept_data = concept_data["subconcepts"][subconcept]
        
        # Get appropriate fields
        available_fields = self.dataset_fields.get(region, self.dataset_fields["USA"])
        if isinstance(available_fields, dict):
            all_fields = available_fields.get("all", [])
        else:
            all_fields = available_fields
        
        # Select fields based on concept requirements
        suitable_fields = self._select_suitable_fields(all_fields, concept_data["field_types"])
        
        # Generate expression based on complexity
        if complexity == "low":
            template = random.choice(self.expression_templates["single_factor"])
            params = {
                "field": random.choice(suitable_fields),
                "window": random.choice(subconcept_data["windows"])
            }
        elif complexity == "high":
            template = random.choice(self.expression_templates["regime_aware"])
            window = random.choice(subconcept_data["windows"])
            params = {
                "field": random.choice(suitable_fields),
                "window": window,
                "regime_window": window * 3,
                "high_vol_signal": f"rank(ts_delta({random.choice(suitable_fields)}, {window//2}))",
                "low_vol_signal": f"ts_zscore({random.choice(suitable_fields)}, {window})"
            }
        else:  # medium
            template = random.choice(self.expression_templates["two_factor"] + 
                                   self.expression_templates["volatility_adjusted"])
            window = random.choice(subconcept_data["windows"])
            params = {
                "field": random.choice(suitable_fields),
                "field1": random.choice(suitable_fields),
                "field2": random.choice(suitable_fields),
                "window": window,
                "w1": round(random.uniform(0.3, 0.7), 2),
                "w2": round(random.uniform(0.3, 0.7), 2),
                "vol_window": int(window * random.uniform(0.8, 1.2))
            }
        
        try:
            expression = template.format(**params)
        except KeyError:
            # Fallback
            field = random.choice(suitable_fields)
            window = random.choice(subconcept_data["windows"])
            expression = f"rank(ts_delta({field}, {window}))"
        
        return {
            "expression": expression,
            "concept": concept,
            "subconcept": subconcept,
            "complexity": complexity,
            "region": region
        }
    
    def _select_suitable_fields(self, all_fields: List[str], field_types: List[str]) -> List[str]:
        """Select suitable fields based on field types."""
        suitable_fields = []
        
        for field_type in field_types:
            if field_type == "price":
                suitable_fields.extend([f for f in all_fields if any(
                    pattern in f.lower() for pattern in ["close", "open", "high", "low", "vwap", "pv1_"]
                )][:3])
            elif field_type == "volume":
                suitable_fields.extend([f for f in all_fields if any(
                    pattern in f.lower() for pattern in ["volume", "turnover", "shares"]
                )][:2])
            elif field_type == "fundamental":
                suitable_fields.extend([f for f in all_fields if any(
                    pattern in f.lower() for pattern in ["revenue", "profit", "cash", "debt"]
                )][:2])
        
        return suitable_fields if suitable_fields else all_fields[:5]
    
    def advanced_hybridize(self, alpha1: Dict, alpha2: Dict, method: str = "intelligent") -> Dict[str, Any]:
        """Advanced hybridization methods."""
        
        concept1, concept2 = alpha1["concept"], alpha2["concept"]
        
        if method == "intelligent":
            if concept1 == "momentum" and concept2 == "mean_reversion":
                # Regime-based switching
                expression = f"trade_when(ts_std_dev(pv1_close, 20) < 0.02, {alpha2['expression']}, {alpha1['expression']})"
            elif concept1 in ["momentum", "volatility"] and concept2 in ["momentum", "volatility"]:
                # Volatility-adjusted combination
                expression = f"divide(add({alpha1['expression']}, {alpha2['expression']}), add(ts_std_dev(pv1_close, 20), 0.01))"
            else:
                # Weighted combination
                w1, w2 = 0.6, 0.4
                expression = f"add(multiply(rank({alpha1['expression']}), {w1}), multiply(rank({alpha2['expression']}), {w2}))"
        elif method == "orthogonal":
            expression = f"regression_neut({alpha1['expression']}, {alpha2['expression']})"
        elif method == "multiplicative":
            expression = f"multiply(sign({alpha1['expression']}), rank({alpha2['expression']}))"
        else:
            # Default: additive
            expression = f"rank(add(zscore({alpha1['expression']}), zscore({alpha2['expression']})))"
        
        return {
            "expression": expression,
            "parent_concepts": [concept1, concept2],
            "method": method,
            "region": alpha1.get('region', 'USA')
        }
    
    def generate_advanced_portfolio(self, n_strategies: int = 15, region: str = "USA", 
                                  hybridization_rate: float = 0.4) -> List[Dict[str, Any]]:
        """Generate portfolio with advanced strategies."""
        
        strategies = []
        concepts = list(self.advanced_concepts.keys())
        
        # Ensure minimum hybridization
        hybridization_rate = max(hybridization_rate, 0.3)
        n_hybrid = int(n_strategies * hybridization_rate)
        n_base = n_strategies - n_hybrid
        
        # Generate base strategies
        for i in range(n_base):
            concept = random.choice(concepts)
            complexity = random.choice(["low", "medium", "high"])
            
            alpha_data = self.generate_sophisticated_alpha(concept, region, complexity)
            
            # Generate metadata using parent class methods
            metadata = self.generate_strategy_metadata(
                alpha_data["expression"], "", region, "AI-sophisticated"
            )
            natural_spec = self.generate_natural_specification(alpha_data["expression"], metadata)
            
            strategy = {
                "natural_spec": natural_spec,
                "fast_expression": alpha_data["expression"],
                "metadata": metadata,
                "generation_info": {
                    "type": "sophisticated_base",
                    "concept": concept,
                    "subconcept": alpha_data["subconcept"],
                    "complexity": complexity
                }
            }
            strategies.append(strategy)
        
        # Generate hybrid strategies
        hybrid_methods = ["intelligent", "orthogonal", "multiplicative"]
        
        for i in range(n_hybrid):
            concept1, concept2 = random.sample(concepts, 2)
            
            alpha1 = self.generate_sophisticated_alpha(concept1, region)
            alpha2 = self.generate_sophisticated_alpha(concept2, region)
            
            method = random.choice(hybrid_methods)
            hybrid_alpha = self.advanced_hybridize(alpha1, alpha2, method)
            
            metadata = self.generate_strategy_metadata(
                hybrid_alpha["expression"], "", region, "AI-advanced-hybrid"
            )
            natural_spec = self.generate_natural_specification(hybrid_alpha["expression"], metadata)
            
            strategy = {
                "natural_spec": natural_spec,
                "fast_expression": hybrid_alpha["expression"],
                "metadata": metadata,
                "generation_info": {
                    "type": "advanced_hybrid",
                    "parent_concepts": hybrid_alpha["parent_concepts"],
                    "hybridization_method": method
                }
            }
            strategies.append(strategy)
        
        random.shuffle(strategies)
        return strategies


def main():
    """Demonstrate advanced alpha generation."""
    
    engine = AdvancedAlphaEngine()
    
    print("Generating advanced alpha portfolio...")
    strategies = engine.generate_advanced_portfolio(n_strategies=10, hybridization_rate=0.5)
    
    print(f"\nGenerated {len(strategies)} advanced strategies:")
    print("=" * 80)
    
    for i, strategy in enumerate(strategies, 1):
        print(f"\n[{i:02d}] {strategy['natural_spec']}")
        print(f"Expression: {strategy['fast_expression']}")
        print(f"Type: {strategy['generation_info']['type']}")
        print(f"Valid: {'✓' if strategy['metadata']['validation']['syntax_ok'] else '✗'}")
        
        if strategy['generation_info']['type'] == 'advanced_hybrid':
            print(f"Parents: {strategy['generation_info']['parent_concepts']}")
            print(f"Method: {strategy['generation_info']['hybridization_method']}")
        else:
            print(f"Concept: {strategy['generation_info']['concept']}")
            print(f"Complexity: {strategy['generation_info']['complexity']}")


if __name__ == "__main__":
    main()