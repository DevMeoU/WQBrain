import os
import json
import random
import re
import math
import time
from typing import List, Dict, Any, Tuple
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

# Import the new modules
from alpha_generator.utils.llm_api_client import chat_with_fallback
from alpha_generator.utils.logger import get_logger
from alpha_generator.utils.api_response_parser import parse_json_from_text_or_raise
from alpha_generator.utils.expression_utils import robustify_expression
from alpha_generator.utils.alpha_validation import compute_ic, ic_summary, bootstrap_ic_pvalue, rolling_ic

# Initialize logger early so it's available for import fallbacks
logger = get_logger(__name__)

# Dynamic WQB integration for fetching live operators
try:
    from wqb import WQBSession
    WQB_AVAILABLE = True
except ImportError:
    WQB_AVAILABLE = False
    logger.warning("WQB package not available. Using static whitelist.")

class AlphaGenerationEngine:
    """
    AI-driven alpha generation engine that creates new fast-expression formulas
    through recombination, symbiosis, and controlled random mixing.
    
    This is the core engine for generating quantitative trading alphas using
    artificial intelligence, financial concepts, and WorldQuant BRAIN integration.
    
    The engine supports multiple generation modes:
    - Base alpha generation using financial concepts
    - Hybrid alpha creation through strategy recombination
    - WorldQuant FAST EXPRESSION format compliance
    - Dynamic operator whitelisting from live BRAIN platform
    
    Attributes:
        use_dynamic_whitelist (bool): Whether to fetch operators from WorldQuant BRAIN
        whitelisted_operators (Dict): Comprehensive operator categories
        dataset_fields (Dict): Available dataset fields by region
        financial_concepts (Dict): Core financial concepts for alpha generation
        
    Examples:
        >>> engine = AlphaGenerationEngine(use_dynamic_whitelist=True)
        >>> alphas = engine.generate_alphas(n_strategies=10, region="USA")
        >>> print(f"Generated {len(alphas)} alpha strategies")
        
        >>> # WorldQuant BRAIN format
        >>> wq_alphas = engine.generate_worldquant_alphas(n_strategies=5)
        >>> for alpha in wq_alphas:
        ...     print(alpha['fast_expression'])
    """
    
    def __init__(self, use_dynamic_whitelist: bool = True):
        """
        Initialize the Alpha Generation Engine.
        
        Args:
            use_dynamic_whitelist (bool): If True, fetch operators from WorldQuant BRAIN.
                                        If False, use static operator whitelist.
                                        Default is True for enhanced coverage.
        
        Note:
            Dynamic whitelist requires WQB package and valid credentials.
            Falls back to static whitelist if dynamic fetching fails.
            
        Raises:
            ImportError: If WQB package is not available when dynamic_whitelist=True
        """
        self.logger = logger
        self.use_dynamic_whitelist = use_dynamic_whitelist and WQB_AVAILABLE
        self.whitelisted_operators = self._load_comprehensive_syntax_operators()
        self.dataset_fields = self._load_dataset_fields()
        self.financial_concepts = self._load_financial_concepts()
        self._dynamic_operators_cache = None
        self._dynamic_datasets_cache = None
        
    def _load_comprehensive_syntax_operators(self) -> Dict[str, List[str]]:
        """
        Load comprehensive operator list from syntax.md documentation.
        This serves as the authoritative reference for all possible operators.
        """
        return {
            "arithmetic": [
                "add", "subtract", "multiply", "divide", "power", "log_diff", 
                "s_log_1p", "nan_mask", "replace", "fraction", "signed_power", 
                "nan_out", "purify"
            ],
            "mathematical": [
                "abs", "ceiling", "floor", "round", "sign", "arc_cos", "arc_sin", 
                "arc_tan", "sigmoid", "tanh"
            ],
            "statistical": [
                "max", "min", "mean", "median", "std_dev", "skewness", "kurtosis", 
                "corr", "covariance", "zscore", "winsorize"
            ],
            "time_series": [
                "ts_delay", "ts_delta", "ts_arg_max", "ts_arg_min", "ts_co_kurtosis",
                "ts_co_skewness", "ts_decay_exp_window", "ts_decay_linear", "ts_ir",
                "ts_max", "ts_min", "ts_moment", "ts_partial_corr", "ts_percentage",
                "ts_poly_regression", "ts_product", "ts_rank", "ts_regression",
                "ts_returns", "ts_scale", "ts_skewness", "ts_std_dev", "ts_step",
                "ts_sum", "ts_theilsen", "ts_triple_corr", "ts_weighted_delay",
                "ts_zscore", "ts_av_diff", "ts_entropy", "ts_rank_gmean_amean_diff",
                "hump", "hump_decay", "jump_decay"
            ],
            "cross_sectional": [
                "normalize", "one_side", "quantile", "rank", "rank_by_side", "generalized_rank",
                "regression_neut", "regression_proj", "scale", "scale_down",
                "truncate", "vector_neut", "vector_proj", "rank_gmean_amean_diff"
            ],
            "group": [
                "group_backfill", "group_coalesce", "group_count", "group_extra",
                "group_max", "group_mean", "group_median", "group_min",
                "group_neutralize", "group_normalize", "group_percentage",
                "group_rank", "group_scale", "group_std_dev", "group_sum",
                "group_vector_neut", "group_vector_proj", "group_zscore"
            ],
            "utility": [
                "convert", "inst_pnl", "pasteurize", "bucket", "kth_element",
                "trade_when", "left_tail", "right_tail", "tail", "keep",
                "filter", "clamp", "densify"
            ]
        }
    
    def _load_dataset_fields(self) -> Dict[str, List[str]]:
        """Load available dataset fields for USA and CHN markets."""
        fields = {"USA": [], "CHN": []}
        
        # Load USA dataset fields
        project_root = Path(__file__).parents[3]
        usa_path = project_root / "reference_documentation" / "datasets_usa.md"
        if usa_path.exists():
            with open(usa_path, "r", encoding="utf-8") as f:
                content = f.read()
                # Extract field names from markdown table
                lines = content.split('\n')
                for line in lines:
                    if '|' in line and not line.startswith('| Field'):
                        parts = line.split('|')
                        if len(parts) > 1:
                            field_name = parts[1].strip()
                            if field_name and not field_name.startswith('-'):
                                fields["USA"].append(field_name)
        
        # Load CHN dataset fields (similar process)
        chn_path = project_root / "reference_documentation" / "datasets_chn.md"
        if chn_path.exists():
            with open(chn_path, "r", encoding="utf-8") as f:
                content = f.read()
                lines = content.split('\n')
                for line in lines:
                    if '|' in line and not line.startswith('| Field'):
                        parts = line.split('|')
                        if len(parts) > 1:
                            field_name = parts[1].strip()
                            if field_name and not field_name.startswith('-'):
                                fields["CHN"].append(field_name)
        
        return fields
    
    def _fetch_dynamic_operators(self) -> List[str]:
        """
        Fetch live operators from WorldQuant BRAIN using WQB session.
        
        Returns:
            List of operator names available in WorldQuant BRAIN
        """
        if not WQB_AVAILABLE:
            logger.warning("WQB package not available. Cannot fetch dynamic operators.")
            return []
        
        if self._dynamic_operators_cache is not None:
            return self._dynamic_operators_cache
        
        try:
            # Initialize WQB session
            # Note: In production, credentials should come from environment variables
            email = os.getenv('WQB_EMAIL', 'leducson2k@gmail.com')
            password = os.getenv('WQB_PASSWORD', 'Deesol!14122024')
            
            logger.info("Fetching live operators from WorldQuant BRAIN...")
            wqbs = WQBSession((email, password))
            
            # Fetch operators
            ops_response = wqbs.search_operators()
            operator_names = []
            
            # Handle case where ops_response might be empty or None
            if not ops_response:
                logger.warning("No response received from WorldQuant BRAIN operators API")
                return []
            
            try:
                operators_data = ops_response.json()
                
                # Check if operators_data is valid
                if not operators_data:
                    logger.warning("Empty JSON response received from WorldQuant BRAIN operators API")
                    return []
                
                # Extract operator names
                if isinstance(operators_data, list):
                    operator_names = [item['name'] for item in operators_data if 'name' in item]
                else:
                    logger.warning(f"Unexpected response format from WorldQuant BRAIN operators API: {type(operators_data)}")
            except ValueError as ve:
                # Handle JSON decode errors specifically
                logger.error(f"Failed to decode JSON from WorldQuant BRAIN operators API: {ve}")
                if hasattr(ops_response, 'text'):
                    logger.debug(f"Response text: {ops_response.text[:200]}...")  # Log first 200 chars
                return []
            except Exception as e:
                # Handle other parsing errors
                logger.error(f"Error parsing response from WorldQuant BRAIN operators API: {e}")
                return []
            
            logger.info(f"Successfully fetched {len(operator_names)} operators from WorldQuant BRAIN")
            self._dynamic_operators_cache = operator_names
            
            return operator_names
            
        except Exception as e:
            logger.error(f"Failed to fetch dynamic operators from WorldQuant BRAIN: {e}")
            import traceback
            logger.debug(f"Full traceback: {traceback.format_exc()}")
            return []
    
    def _fetch_dynamic_datasets(self, region: str = "USA", delay: int = 1, universe: str = "TOP3000") -> List[Dict[str, Any]]:
        """
        Fetch live datasets from WorldQuant BRAIN using WQB session.
        
        Args:
            region: Market region (USA, CHN, etc.)
            delay: Trading delay in days
            universe: Trading universe (TOP3000, etc.)
        
        Returns:
            List of dataset information from WorldQuant BRAIN
        """
        if not WQB_AVAILABLE:
            logger.warning("WQB package not available. Cannot fetch dynamic datasets.")
            return []
        
        if self._dynamic_datasets_cache is not None:
            return self._dynamic_datasets_cache
        
        try:
            # Initialize WQB session
            email = os.getenv('WQB_EMAIL', 'leducson2k@gmail.com')
            password = os.getenv('WQB_PASSWORD', 'Deesol!14122024')
            
            logger.info(f"Fetching live datasets from WorldQuant BRAIN for region {region}...")
            wqbs = WQBSession((email, password))
            
            # Fetch datasets with required arguments
            datasets_response = wqbs.search_datasets(region, delay, universe)
            datasets_data = []
            
            # Handle case where datasets_response might be empty or None
            if not datasets_response:
                logger.warning("No response received from WorldQuant BRAIN datasets API")
                return []
            
            for resp in datasets_response:
                try:
                    # Check if response has content before parsing
                    if hasattr(resp, 'text') and not resp.text:
                        logger.warning("Empty response received from WorldQuant BRAIN datasets API")
                        continue
                    
                    response_json = resp.json()
                    
                    # Check if response_json is valid
                    if not response_json:
                        logger.warning("Empty JSON response received from WorldQuant BRAIN datasets API")
                        continue
                    
                    if 'results' in response_json:
                        datasets_data.extend(response_json['results'])
                except ValueError as ve:
                    # Handle JSON decode errors specifically
                    logger.error(f"Failed to decode JSON from WorldQuant BRAIN datasets API: {ve}")
                    if hasattr(resp, 'text'):
                        logger.debug(f"Response text: {resp.text[:200]}...")  # Log first 200 chars
                    continue
                except Exception as e:
                    # Handle other parsing errors
                    logger.error(f"Error parsing response from WorldQuant BRAIN datasets API: {e}")
                    continue
            
            logger.info(f"Successfully fetched {len(datasets_data)} datasets from WorldQuant BRAIN")
            self._dynamic_datasets_cache = datasets_data
            
            return datasets_data
            
        except Exception as e:
            logger.error(f"Failed to fetch dynamic datasets from WorldQuant BRAIN: {e}")
            import traceback
            logger.debug(f"Full traceback: {traceback.format_exc()}")
            return []
    
    def get_worldquant_whitelist(self) -> set:
        """
        Get the current WorldQuant operator whitelist.
        Uses dynamic fetching if available, otherwise falls back to static list.
        
        Returns:
            Set of allowed operator names for WorldQuant FAST EXPRESSION
        """
        if self.use_dynamic_whitelist:
            dynamic_ops = self._fetch_dynamic_operators()
            if dynamic_ops:
                return set(dynamic_ops)
        
        # Fallback to static whitelist
        static_whitelist = {
            "rank", "ts_rank", "delta", "ts_mean", "ts_stddev", "decay_linear", 
            "scale", "indneutralize", "correlation", "covariance", "delay", 
            "abs", "signedpower"
        }
        
        logger.info(f"Using static WorldQuant whitelist with {len(static_whitelist)} operators")
        return static_whitelist
    
    def _load_financial_concepts(self) -> Dict[str, Dict[str, Any]]:
        """Load financial and economic concepts for alpha generation."""
        return {
            "momentum": {
                "description": "Price and volume momentum strategies",
                "time_windows": [5, 10, 20, 60, 120, 252],
                "operators": ["ts_delta", "ts_rank", "ts_returns", "ts_regression"],
                "fields": ["close", "volume", "vwap", "high", "low"]
            },
            "mean_reversion": {
                "description": "Mean reversion and contrarian strategies",
                "time_windows": [5, 10, 20, 40],
                "operators": ["ts_zscore", "zscore", "ts_av_diff", "rank"],
                "fields": ["close", "returns", "volume"]
            },
            "volatility": {
                "description": "Volatility-based strategies",
                "time_windows": [5, 10, 20, 60],
                "operators": ["ts_std_dev", "std_dev", "ts_rank", "rank"],
                "fields": ["returns", "high", "low", "close"]
            },
            "liquidity": {
                "description": "Liquidity and trading activity",
                "time_windows": [5, 10, 20],
                "operators": ["ts_sum", "ts_mean", "rank", "ts_rank"],
                "fields": ["volume", "turnover", "vwap"]
            },
            "value": {
                "description": "Fundamental value strategies",
                "operators": ["rank", "zscore", "normalize"],
                "fields": ["pe_ratio", "pb_ratio", "dividend_yield", "market_cap"]
            },
            "quality": {
                "description": "Quality and profitability metrics",
                "operators": ["rank", "zscore", "ts_delta"],
                "fields": ["roa", "roe", "profit_margin", "debt_ratio"]
            }
        }

    def generate_seed_alpha(self, concept: str, region: str = "USA") -> Dict[str, Any]:
        """Generate a seed alpha based on a financial concept."""
        concept_data = self.financial_concepts.get(concept, self.financial_concepts["momentum"])
        available_fields = self.dataset_fields.get(region, self.dataset_fields["USA"])
        
        # Select random parameters
        time_window = random.choice(concept_data.get("time_windows", [20]))
        operator = random.choice(concept_data["operators"])
        
        # Find suitable fields from available dataset
        suitable_fields = []
        for field_pattern in concept_data["fields"]:
            matches = [f for f in available_fields if field_pattern.lower() in f.lower()]
            suitable_fields.extend(matches[:3])  # Limit to avoid too many options
        
        if not suitable_fields:
            # Fallback to common price/volume fields
            suitable_fields = [f for f in available_fields if any(
                pattern in f.lower() for pattern in ["close", "volume", "high", "low", "vwap"]
            )][:5]
        
        field = random.choice(suitable_fields) if suitable_fields else "pv1_close"
        
        # Generate basic expression
        if operator in ["ts_delta", "ts_rank", "ts_returns", "ts_std_dev", "ts_zscore"]:
            expression = f"{operator}({field}, {time_window})"
        elif operator in ["rank", "zscore", "normalize"]:
            if concept in ["momentum", "volatility"]:
                inner_expr = f"ts_delta({field}, {time_window})"
                expression = f"{operator}({inner_expr})"
            else:
                expression = f"{operator}({field})"
        else:
            expression = f"{operator}({field})"
        
        return {
            "expression": expression,
            "concept": concept,
            "field": field,
            "time_window": time_window,
            "operator": operator,
            "region": region
        }

    def hybridize_alphas(self, alpha1: Dict, alpha2: Dict, method: str = "linear_combination") -> Dict[str, Any]:
        """Hybridize two seed alphas using various recombination methods."""
        
        if method == "linear_combination":
            # Linear combination with random weights
            weight1 = round(random.uniform(0.3, 0.7), 2)
            weight2 = round(1 - weight1, 2)
            expression = f"add(multiply({alpha1['expression']}, {weight1}), multiply({alpha2['expression']}, {weight2}))"
            
        elif method == "ratio":
            # Ratio-based combination
            expression = f"divide({alpha1['expression']}, add({alpha2['expression']}, 1))"
            
        elif method == "conditional":
            # Conditional combination
            condition = f"rank({alpha1['expression']})"
            expression = f"trade_when({condition} > 0.5, {alpha1['expression']}, {alpha2['expression']})"
            
        elif method == "correlation_neutralized":
            # Neutralize one alpha against another
            expression = f"regression_neut({alpha1['expression']}, {alpha2['expression']})"
            
        elif method == "momentum_mean_reversion":
            # Combine momentum and mean reversion
            momentum_part = alpha1['expression'] if alpha1['concept'] == 'momentum' else alpha2['expression']
            mr_part = alpha2['expression'] if alpha1['concept'] == 'momentum' else alpha1['expression']
            expression = f"subtract({momentum_part}, ts_decay_linear({mr_part}, 10))"
            
        else:  # default to multiplication
            expression = f"multiply({alpha1['expression']}, {alpha2['expression']})"
        
        return {
            "expression": expression,
            "parent_concepts": [alpha1['concept'], alpha2['concept']],
            "method": method,
            "region": alpha1.get('region', 'USA')
        }

    def add_complexity_layer(self, base_expression: str, layer_type: str = "random") -> str:
        """Add a complexity layer to enhance the alpha expression."""
        
        complexity_layers = {
            "ranking": f"rank({base_expression})",
            "zscore": f"zscore({base_expression})",
            "neutralization": f"group_neutralize({base_expression}, sector)",
            "time_decay": f"ts_decay_linear({base_expression}, 20)",
            "volatility_adjust": f"divide({base_expression}, add(ts_std_dev({base_expression}, 20), 0.01))",
            "momentum_filter": f"multiply({base_expression}, sign(ts_delta({base_expression}, 5)))",
            "outlier_filter": f"winsorize({base_expression}, 3)",
            "scale_normalize": f"scale(normalize({base_expression}))"
        }
        
        if layer_type == "random":
            layer_type = random.choice(list(complexity_layers.keys()))
        
        return complexity_layers.get(layer_type, f"rank({base_expression})")

    def validate_expression(self, expression: str, region: str = "USA") -> Dict[str, Any]:
        """Validate a fast expression for syntax and semantic correctness."""
        validation_result = {
            "syntax_ok": True,
            "issues": [],
            "warnings": []
        }
        
        try:
            # Check for balanced parentheses
            if expression.count('(') != expression.count(')'):
                validation_result["syntax_ok"] = False
                validation_result["issues"].append("Unbalanced parentheses")
            
            # Check for forbidden operators
            forbidden_patterns = [
                r'mdl175_\w+',  # Forbidden mdl175_ operators
                r'rank_by_side',  # Specific forbidden operator
                r'\.\w+',  # Object method calls (not allowed in FEL)
            ]
            
            for pattern in forbidden_patterns:
                if re.search(pattern, expression):
                    validation_result["syntax_ok"] = False
                    validation_result["issues"].append(f"Forbidden pattern detected: {pattern}")
            
            # Check for valid field references
            available_fields = self.dataset_fields.get(region, [])
            field_matches = re.findall(r'\b[a-zA-Z][a-zA-Z0-9_]*\b', expression)
            
            # Get all valid operators
            all_operators = []
            for category in self.whitelisted_operators.values():
                all_operators.extend(category)
            
            for field in field_matches:
                if field not in all_operators and field not in ['sector', 'industry'] and not field.replace('.', '').isdigit():
                    if field not in available_fields:
                        validation_result["warnings"].append(f"Potentially invalid field: {field}")
            
            # Check expression length (practical limit)
            if len(expression) > 1000:
                validation_result["warnings"].append("Expression is very long, may impact performance")
                
        except Exception as e:
            validation_result["syntax_ok"] = False
            validation_result["issues"].append(f"Validation error: {str(e)}")
        
        return validation_result

    def generate_strategy_metadata(self, expression: str, natural_spec: str, region: str = "USA", 
                                 universe: str = "TOP3000", generation_method: str = "AI-mixed") -> Dict[str, Any]:
        """Generate complete metadata for a strategy."""
        
        validation = self.validate_expression(expression, region)
        
        # Determine expected behavior based on operators used
        expected_behavior = "Unknown"
        if any(op in expression for op in ["ts_delta", "ts_returns", "momentum"]):
            expected_behavior = "Momentum-based with trend following characteristics"
        elif any(op in expression for op in ["zscore", "ts_zscore", "mean"]):
            expected_behavior = "Mean reversion with contrarian signals"
        elif any(op in expression for op in ["rank", "quantile"]):
            expected_behavior = "Cross-sectional ranking strategy"
        elif any(op in expression for op in ["vol", "std_dev"]):
            expected_behavior = "Volatility-based strategy"
        
        # Risk assessment
        risk_notes = []
        if "divide" in expression and "add" not in expression:
            risk_notes.append("Division without protection against zero values")
        if len(re.findall(r'ts_\w+', expression)) > 3:
            risk_notes.append("High time-series complexity may increase turnover")
        if "leverage" in expression.lower() or "debt" in expression.lower():
            risk_notes.append("Fundamental-based strategy may have sector bias")
        
        return {
            "region": region,
            "universe": universe,
            "instrument_type": "Equity",
            "config": {
                "delay": 1,
                "neutralization": "None",
                "decay": 0,
                "truncation": 0.01,
                "pasteurization": True,
                "unit_handling": "Shares",
                "nan_handling": "Exclude"
            },
            "generation": generation_method,
            "constraints": {
                "max_position": 0.05,
                "max_turnover": 1.0,
                "min_holding_period": 1
            },
            "expected_behavior": expected_behavior,
            "risk_notes": "; ".join(risk_notes) if risk_notes else "Low risk profile detected",
            "validation": validation
        }

    def generate_natural_specification(self, expression: str, metadata: Dict) -> str:
        """Generate a human-readable natural language specification for the strategy."""
        
        try:
            prompt = f"""
            Generate a concise, professional natural language description for this quantitative alpha strategy.
            
            Fast Expression: {expression}
            Expected Behavior: {metadata.get('expected_behavior', 'Unknown')}
            Region: {metadata.get('region', 'USA')}
            
            Requirements:
            - Maximum 2 sentences
            - Focus on the financial intuition and strategy logic
            - Mention key time horizons if applicable
            - Avoid technical jargon
            - Be specific about what signals the strategy captures
            
            Example format: "20-day momentum combined with 5-day mean reversion, normalized by industry ranking."
            
            Generate ONLY the description, nothing else:
            """
            
            response_content, used_model = chat_with_fallback(
                messages=[{"role": "user", "content": prompt}], 
                max_tokens=100
            )
            
            # Clean up the response
            natural_spec = response_content.strip().replace('"', '').replace('\n', ' ')
            
            # Fallback if AI generation fails
            if len(natural_spec) < 10:
                natural_spec = self._generate_fallback_description(expression)
            
            return natural_spec
            
        except Exception as e:
            logger.warning(f"Failed to generate natural specification via LLM: {e}")
            return self._generate_fallback_description(expression)
    
    def _generate_fallback_description(self, expression: str) -> str:
        """Generate a fallback description based on expression analysis."""
        
        if "ts_delta" in expression and "rank" in expression:
            return "Price momentum strategy based on recent price changes and cross-sectional ranking."
        elif "zscore" in expression:
            return "Mean reversion strategy using z-score normalization for entry signals."
        elif "ts_std_dev" in expression or "volatility" in expression.lower():
            return "Volatility-based strategy targeting periods of market stress or calm."
        elif "volume" in expression.lower():
            return "Volume-based strategy incorporating trading activity and liquidity signals."
        elif "divide" in expression and "add" in expression:
            return "Ratio-based strategy combining multiple fundamental or technical indicators."
        else:
            return "Quantitative strategy combining multiple market factors for alpha generation."

    def generate_alphas(self, n_strategies: int = 10, region: str = "USA", 
                       hybridization_rate: float = 0.3) -> List[Dict[str, Any]]:
        """
        Generate N new alpha strategies with controlled hybridization.
        
        Args:
            n_strategies: Number of strategies to generate
            region: Market region (USA, CHN)
            hybridization_rate: Percentage of strategies that should be hybridized (minimum 0.3)
        
        Returns:
            List of complete alpha strategies with Natural Spec, Fast-Expression, and Metadata
        """
        
        if hybridization_rate < 0.3:
            hybridization_rate = 0.3
            logger.warning("Hybridization rate increased to minimum 30%")
        
        strategies = []
        concepts = list(self.financial_concepts.keys())
        hybridization_methods = [
            "linear_combination", "ratio", "conditional", 
            "correlation_neutralized", "momentum_mean_reversion"
        ]
        
        n_hybrid = int(n_strategies * hybridization_rate)
        n_base = n_strategies - n_hybrid
        
        # Generate base strategies
        for i in range(n_base):
            concept = random.choice(concepts)
            seed_alpha = self.generate_seed_alpha(concept, region)
            
            # Add complexity layer with some probability
            if random.random() < 0.6:
                layer_type = random.choice(["ranking", "zscore", "time_decay", "volatility_adjust"])
                enhanced_expression = self.add_complexity_layer(seed_alpha["expression"], layer_type)
            else:
                enhanced_expression = seed_alpha["expression"]
            
            # Generate metadata
            metadata = self.generate_strategy_metadata(enhanced_expression, "", region)
            
            # Generate natural specification
            natural_spec = self.generate_natural_specification(enhanced_expression, metadata)
            
            strategy = {
                "natural_spec": natural_spec,
                "fast_expression": enhanced_expression,
                "metadata": metadata,
                "generation_info": {
                    "type": "base_strategy",
                    "concept": concept,
                    "complexity_added": random.random() < 0.6
                }
            }
            
            strategies.append(strategy)
        
        # Generate hybrid strategies
        for i in range(n_hybrid):
            # Select two different concepts for hybridization
            concept1, concept2 = random.sample(concepts, 2)
            seed1 = self.generate_seed_alpha(concept1, region)
            seed2 = self.generate_seed_alpha(concept2, region)
            
            # Hybridize
            method = random.choice(hybridization_methods)
            hybrid_alpha = self.hybridize_alphas(seed1, seed2, method)
            
            # Add additional complexity with some probability
            if random.random() < 0.4:
                layer_type = random.choice(["neutralization", "outlier_filter", "scale_normalize"])
                final_expression = self.add_complexity_layer(hybrid_alpha["expression"], layer_type)
            else:
                final_expression = hybrid_alpha["expression"]
            
            # Generate metadata
            metadata = self.generate_strategy_metadata(
                final_expression, "", region, generation_method="AI-hybrid"
            )
            
            # Generate natural specification
            natural_spec = self.generate_natural_specification(final_expression, metadata)
            
            strategy = {
                "natural_spec": natural_spec,
                "fast_expression": final_expression,
                "metadata": metadata,
                "generation_info": {
                    "type": "hybrid_strategy",
                    "parent_concepts": hybrid_alpha["parent_concepts"],
                    "hybridization_method": method,
                    "complexity_added": random.random() < 0.4
                }
            }
            
            strategies.append(strategy)
        
        # Shuffle strategies to mix base and hybrid
        random.shuffle(strategies)
        
        # Log generation summary
        logger.info(f"Generated {n_strategies} strategies: {n_base} base + {n_hybrid} hybrid")
        logger.info(f"Hybridization rate: {hybridization_rate:.1%}")
        
        validation_summary = {
            "valid": sum(1 for s in strategies if s["metadata"]["validation"]["syntax_ok"]),
            "with_warnings": sum(1 for s in strategies if s["metadata"]["validation"]["warnings"]),
            "invalid": sum(1 for s in strategies if not s["metadata"]["validation"]["syntax_ok"])
        }
        
        logger.info(f"Validation summary: {validation_summary}")
        
        return strategies

    def generate_worldquant_alphas(self, n_strategies: int = 10, region: str = "USA", theme: str = None) -> List[Dict[str, Any]]:
        """
        Generate alpha formulas using the WorldQuant FAST EXPRESSION prompt.
        Uses dynamic operator whitelist when available.
        
        Args:
            n_strategies: Number of strategies to generate
            region: Market region (default: USA)
            theme: Optional theme to focus generation on (e.g., momentum, volatility)
        
        Returns:
            List of alpha strategies with WorldQuant format and metadata
        """
        
        # Get current whitelist (dynamic or static)
        wq_whitelist = self.get_worldquant_whitelist()
        whitelist_str = ", ".join(sorted(wq_whitelist))
        
        # Get available datasets if using dynamic fetching
        available_datasets = self.get_available_datasets(region)
        datasets_info = ""
        if available_datasets:
            # Create a summary of available datasets
            dataset_names = [ds.get('name', 'unknown') for ds in available_datasets[:20]]  # Limit to first 20
            datasets_info = f"\n\nAvailable datasets (live from BRAIN): {', '.join(dataset_names)}"
        
        whitelist_source = "dynamic (live from BRAIN)" if self.use_dynamic_whitelist and self._dynamic_operators_cache else "static"
        
        # Add theme information to the prompt if provided
        theme_info = ""
        if theme:
            theme_info = f"\n\nFocus on {theme} strategies."
        
        worldquant_prompt = f"""
You are an AI generating financial alpha expressions. 
Return ONLY a single valid JSON object. 
Do not include explanations, comments, or extra text.
Ensure all strings are enclosed in double quotes and escaped properly.

REQUIREMENTS:

1. **FAST EXPRESSION rules**:
   - Allowed operators/functions ({whitelist_source}): {whitelist_str}
   - Allowed variables: open, high, low, close, volume, vwap, returns, IndClass.industry, IndClass.subindustry.
   - Strictly forbid any operators/functions outside the whitelist (e.g., mean, std_dev, nan_out, one_side, trade_when, if, case, etc.).
   - Must be a single-line formula, balanced parentheses, correct minimum argument count per function.{datasets_info}{theme_info}

2. **Strategy diversity**:
   - Include a range of strategy types: momentum, mean_reversion, volatility, hybrid, liquidity.
   - At least 30% of the outputs must be "hybrid" strategies combining 2 or more different signal types.

3. **Metadata fields**:
   - `strategy_type`: one of momentum, mean_reversion, volatility, hybrid, liquidity.
   - `region`: default to "{region}" unless specified otherwise.
   - `generation`: "AI-mixed".
   - `config`: include lookback periods, decay, neutralization group if used.
   - `constraints`: `{{ "whitelist_only": true }}`.
   - `expected_behavior`: short description of how the alpha aims to generate returns.
   - `risk_notes`: potential risks or limitations.
   - `validation`: `{{ "syntax_ok": true, "issues": [] }}`.

4. **Simulation Settings Mapping**:
   Based on `strategy_type`, attach `sim_settings` to each alpha:

   | strategy_type  | neutralization | decay | weighting | universe     |
   |----------------|----------------|-------|-----------|-------------|
   | momentum       | industry       | 9     | scale     | TOP3000      |
   | mean_reversion | industry       | 4     | scale     | TOP3000      |
   | volatility     | market         | 6     | scale     | TOP3000      |
   | hybrid         | industry       | 6     | scale     | TOP3000      |
   | liquidity      | industry       | 4     | scale     | LIQUID3000   |

5. **Output format**:
   - Return a **valid JSON array**.
   - Each element must have this structure:
     ```json
     {{
       "spec": "Short human-readable description of the alpha idea",
       "expression": "FAST EXPRESSION here",
       "metadata": {{
         "strategy_type": "...",
         "region": "{region}",
         "generation": "AI-mixed",
         "config": {{ ... }},
         "constraints": {{ "whitelist_only": true }},
         "expected_behavior": "...",
         "risk_notes": "...",
         "validation": {{ "syntax_ok": true, "issues": [] }}
       }},
       "sim_settings": {{
         "neutralization": "...",
         "decay": N,
         "weighting": "scale",
         "universe": "..."
       }}
     }}
     ```

6. **CRITICAL FORMATTING RULES**:
   - START your response with [ and END with ]
   - DO NOT include any text before the opening [ or after the closing ]
   - DO NOT include any explanations, comments, or markdown formatting
   - DO NOT wrap the JSON in code blocks (no ```json ... ```)
   - Each alpha must be a valid JSON object within the array
   - All field names must be enclosed in double quotes
   - All string values must be enclosed in double quotes
   - Numbers must not be enclosed in quotes
   - Boolean values must be true or false (not quoted)
   - Ensure proper escaping of special characters within strings
   - ENSURE ALL STRINGS ARE PROPERLY TERMINATED WITH CLOSING QUOTES
   - ENSURE ALL JSON IS COMPLETELY FORMATTED WITHOUT CUTTING OFF

Generate {n_strategies} alphas according to these rules. Return ONLY the JSON array, nothing else.
"""
        
        try:
            response_content, used_model = chat_with_fallback(
                messages=[{"role": "user", "content": worldquant_prompt}], 
                max_tokens=4000
            )
            
            # Parse JSON response with enhanced error handling
            try:
                response_data = parse_json_from_text_or_raise(response_content)
            except Exception as parse_error:
                logger.error(f"Failed to parse JSON from LLM response: {parse_error}")
                logger.debug(f"Raw response content (first 1000 chars): {response_content[:1000] if response_content else 'None'}")
                # Save the full response for debugging
                try:
                    with open("bad_responses.log", "a", encoding="utf-8") as f:
                        f.write(f"---- RAW RESPONSE ({time.strftime('%Y-%m-%d %H:%M:%S')}) ----\n")
                        f.write(f"Model: {used_model}\n")
                        f.write(response_content + "\n\n")
                except Exception as log_error:
                    logger.warning(f"Failed to write bad response to log: {log_error}")
                # Try to extract any usable alphas from partial response
                partial_alphas = self._extract_partial_alphas(response_content, region)
                if partial_alphas:
                    logger.info(f"Recovered {len(partial_alphas)} alphas from partial response")
                    return partial_alphas
                # Raise the error to trigger fallback
                raise
            
            # Handle different response formats
            if isinstance(response_data, dict):
                # If we get a dict, check if it has a 'strategies' key (from error logs)
                if 'strategies' in response_data:
                    logger.warning("LLM returned strategies in unexpected format. Attempting to convert...")
                    # Convert to the expected format
                    alphas_data = self._convert_strategies_to_alphas(response_data['strategies'], region)
                else:
                    # Try to treat the dict as a single alpha
                    alphas_data = [response_data]
            elif isinstance(response_data, list):
                # Expected format
                alphas_data = response_data
            else:
                raise ValueError(f"Unexpected response type: {type(response_data)}")
            
            if not isinstance(alphas_data, list):
                raise ValueError("Response must be a JSON array")
            
            # Validate and process each alpha
            processed_alphas = []
            for i, alpha in enumerate(alphas_data):
                if not isinstance(alpha, dict):
                    logger.warning(f"Alpha {i+1} is not a valid dictionary, skipping")
                    continue
                
                # Validate required fields
                required_fields = ["spec", "expression", "metadata", "sim_settings"]
                missing_fields = [field for field in required_fields if field not in alpha]
                if missing_fields:
                    logger.warning(f"Alpha {i+1} missing required fields {missing_fields}, attempting to fix...")
                    # Try to fix missing fields
                    alpha = self._fix_alpha_format(alpha, region)
                
                # Double-check that all required fields are now present
                if not all(field in alpha for field in required_fields):
                    logger.warning(f"Alpha {i+1} still missing required fields after fix attempt, skipping")
                    continue
                
                # Additional validation for expression
                expression = alpha.get("expression", "")
                validation_result = self._validate_worldquant_expression(expression)
                
                # Update validation in metadata
                if "metadata" in alpha and "validation" in alpha["metadata"]:
                    alpha["metadata"]["validation"] = validation_result
                
                # Convert to internal format for consistency
                processed_alpha = {
                    "natural_spec": alpha["spec"],
                    "fast_expression": expression,
                    "metadata": {
                        "region": alpha["metadata"].get("region", region),
                        "universe": alpha["sim_settings"].get("universe", "TOP3000"),
                        "instrument_type": "Equity",
                        "config": alpha["metadata"].get("config", {}),
                        "generation": alpha["metadata"].get("generation", "AI-mixed"),
                        "constraints": alpha["metadata"].get("constraints", {"whitelist_only": True}),
                        "expected_behavior": alpha["metadata"].get("expected_behavior", ""),
                        "risk_notes": alpha["metadata"].get("risk_notes", ""),
                        "validation": validation_result
                    },
                    "generation_info": {
                        "type": "hybrid_strategy" if alpha["metadata"].get("strategy_type") == "hybrid" else "base_strategy",
                        "concept": alpha["metadata"].get("strategy_type", "unknown"),
                        "complexity_added": True,
                        "worldquant_format": True
                    },
                    "sim_settings": alpha["sim_settings"]
                }
                
                processed_alphas.append(processed_alpha)
            
            logger.info(f"Successfully generated {len(processed_alphas)} WorldQuant format alphas using {used_model}")
            logger.info(f"Whitelist source: {whitelist_source} ({len(wq_whitelist)} operators)")
            return processed_alphas
            
        except Exception as e:
            logger.error(f"Failed to generate WorldQuant alphas: {e}")
            # Fallback to traditional generation method
            logger.info("Falling back to traditional generation method")
            return self.generate_alphas(n_strategies, region, hybridization_rate=0.3)
    
    def _convert_strategies_to_alphas(self, strategies: List[Dict], region: str = "USA") -> List[Dict]:
        """
        Convert strategies from the error log format to the expected WorldQuant alpha format.
        
        Args:
            strategies: List of strategy dictionaries from LLM response
            region: Target region for the alphas
            
        Returns:
            List of properly formatted alpha dictionaries
        """
        converted_alphas = []
        
        for strategy in strategies:
            # Extract information from the strategy
            spec = strategy.get("trading_strategy", strategy.get("description", "Unknown strategy"))
            description = strategy.get("description", "")
            
            # Create a basic expression based on the description (this is a fallback)
            expression = self._generate_fallback_expression(description)
            
            # Determine strategy type based on keywords in the description
            strategy_type = self._infer_strategy_type(description)
            
            # Create the alpha in the expected format
            alpha = {
                "spec": spec,
                "expression": expression,
                "metadata": {
                    "strategy_type": strategy_type,
                    "region": region,
                    "generation": "AI-mixed",
                    "config": {},
                    "constraints": {"whitelist_only": True},
                    "expected_behavior": description[:200] + "..." if len(description) > 200 else description,
                    "risk_notes": "Generated from fallback conversion",
                    "validation": {"syntax_ok": True, "issues": []}
                },
                "sim_settings": {
                    "neutralization": "industry" if strategy_type in ["momentum", "mean_reversion", "hybrid"] else "market",
                    "decay": 6,  # Default value
                    "weighting": "scale",
                    "universe": "LIQUID3000" if strategy_type == "liquidity" else "TOP3000"
                }
            }
            
            converted_alphas.append(alpha)
        
        return converted_alphas
    
    def _fix_alpha_format(self, alpha: Dict, region: str = "USA") -> Dict:
        """
        Attempt to fix missing fields in an alpha to match the expected format.
        
        Args:
            alpha: Alpha dictionary that may be missing required fields
            region: Target region for the alpha
            
        Returns:
            Fixed alpha dictionary with all required fields
        """
        # Ensure required top-level fields exist
        if "spec" not in alpha:
            alpha["spec"] = alpha.get("trading_strategy", alpha.get("description", "Unknown strategy"))
        
        if "expression" not in alpha:
            # Generate a fallback expression
            description = alpha.get("description", "")
            alpha["expression"] = self._generate_fallback_expression(description)
        
        # Ensure metadata exists
        if "metadata" not in alpha:
            alpha["metadata"] = {}
        
        # Ensure required metadata fields exist
        metadata = alpha["metadata"]
        if "strategy_type" not in metadata:
            description = alpha.get("description", "")
            metadata["strategy_type"] = self._infer_strategy_type(description)
        if "region" not in metadata:
            metadata["region"] = region
        if "generation" not in metadata:
            metadata["generation"] = "AI-mixed"
        if "config" not in metadata:
            metadata["config"] = {}
        if "constraints" not in metadata:
            metadata["constraints"] = {"whitelist_only": True}
        if "expected_behavior" not in metadata:
            description = alpha.get("description", "")
            metadata["expected_behavior"] = description[:200] + "..." if len(description) > 200 else description
        if "risk_notes" not in metadata:
            metadata["risk_notes"] = "Auto-generated metadata"
        if "validation" not in metadata:
            metadata["validation"] = {"syntax_ok": True, "issues": []}
        
        # Ensure sim_settings exists
        if "sim_settings" not in alpha:
            strategy_type = metadata.get("strategy_type", "hybrid")
            alpha["sim_settings"] = {
                "neutralization": "industry" if strategy_type in ["momentum", "mean_reversion", "hybrid"] else "market",
                "decay": 6,
                "weighting": "scale",
                "universe": "LIQUID3000" if strategy_type == "liquidity" else "TOP3000"
            }
        
        return alpha
    
    def _infer_strategy_type(self, description: str) -> str:
        """Infer strategy type from description keywords."""
        description_lower = description.lower()
        
        if any(keyword in description_lower for keyword in ["momentum", "trend", "rnn", "lstm"]):
            return "momentum"
        elif any(keyword in description_lower for keyword in ["mean reversion", "reversion", "contrarian"]):
            return "mean_reversion"
        elif any(keyword in description_lower for keyword in ["volatility", "variance", "std_dev"]):
            return "volatility"
        elif any(keyword in description_lower for keyword in ["liquidity", "volume", "turnover"]):
            return "liquidity"
        else:
            return "hybrid"  # Default to hybrid for mixed strategies
    
    def _generate_fallback_expression(self, description: str) -> str:
        """Generate a fallback expression based on description keywords."""
        description_lower = description.lower()
        
        if "momentum" in description_lower or "trend" in description_lower:
            return "ts_rank(ts_delta(close, 5), 10)"
        elif "mean reversion" in description_lower or "reversion" in description_lower:
            return "scale(zscore(close))"
        elif "volatility" in description_lower:
            return "ts_stddev(returns, 20)"
        elif "volume" in description_lower or "liquidity" in description_lower:
            return "ts_rank(volume, 10)"
        else:
            # Generic expression
            return "rank(ts_delta(close, 1))"
    
    def _validate_worldquant_expression(self, expression: str) -> Dict[str, Any]:
        """
        Validate expression against WorldQuant FAST EXPRESSION whitelist.
        Uses dynamic operator fetching when available.
        
        Args:
            expression: The alpha expression to validate
            
        Returns:
            Validation result with syntax_ok, issues, and warnings
        """
        validation_result = {
            "syntax_ok": True,
            "issues": [],
            "warnings": []
        }
        
        # Get current WorldQuant whitelist (dynamic or static)
        wq_whitelist = self.get_worldquant_whitelist()
        
        wq_variables = {
            "open", "high", "low", "close", "volume", "vwap", "returns", 
            "IndClass.industry", "IndClass.subindustry"
        }
        
        # Check for balanced parentheses
        if expression.count('(') != expression.count(')'):
            validation_result["syntax_ok"] = False
            validation_result["issues"].append("Unbalanced parentheses")
        
        # Check for forbidden operators (not in whitelist)
        # Extract function calls
        function_pattern = r'([a-zA-Z_][a-zA-Z0-9_]*(?:\.[a-zA-Z_][a-zA-Z0-9_]*)?)\s*\('
        functions_used = re.findall(function_pattern, expression)
        
        for func in functions_used:
            if func not in wq_whitelist and func not in wq_variables:
                validation_result["syntax_ok"] = False
                validation_result["issues"].append(f"Forbidden operator: {func}")
        
        # Check for forbidden patterns (enhanced with dynamic awareness)
        forbidden_patterns = [
            r'\bmean\b(?!_)',  # mean but not ts_mean
            r'\bstd_dev\b(?!_)',  # std_dev but not ts_stddev
            r'\bnan_out\b',
            r'\bone_side\b',
            r'\btrade_when\b',
            r'\bif\b',
            r'\bcase\b',
            r'mdl175_',
            r'rank_by_side'
        ]
        
        # Add any additional patterns based on what's NOT in the dynamic whitelist
        if self.use_dynamic_whitelist and wq_whitelist:
            # Create patterns for common operators that might not be in the dynamic list
            common_but_maybe_forbidden = [
                "median", "mode", "quantile", "percentile", "winsorize",
                "neutralize", "demean", "outlier", "trim"
            ]
            
            for op in common_but_maybe_forbidden:
                if op not in wq_whitelist:
                    forbidden_patterns.append(f'\\b{op}\\b')
        
        for pattern in forbidden_patterns:
            if re.search(pattern, expression):
                validation_result["syntax_ok"] = False
                validation_result["issues"].append(f"Forbidden pattern: {pattern}")
        
        # Check for proper variable usage
        variable_pattern = r'\b[a-zA-Z][a-zA-Z0-9_.]*\b'
        variables_used = re.findall(variable_pattern, expression)
        
        for var in variables_used:
            if (var not in wq_whitelist and 
                var not in wq_variables and 
                not var.replace('.', '').replace('_', '').isdigit() and
                var not in ['industry', 'subindustry']):
                validation_result["warnings"].append(f"Potentially invalid variable: {var}")
        
        # Add information about whitelist source
        validation_result["whitelist_source"] = "dynamic" if self.use_dynamic_whitelist and self._dynamic_operators_cache else "static"
        validation_result["operators_checked"] = len(wq_whitelist)
        
        return validation_result

    def _extract_partial_alphas(self, response_text: str, region: str = "USA") -> List[Dict[str, Any]]:
        """
        Attempt to extract partial alphas from a malformed or incomplete response.
        This is a fallback mechanism when JSON parsing fails completely.
        
        Args:
            response_text: The raw response text from the LLM
            region: Target region for the alphas
            
        Returns:
            List of recovered alpha strategies
        """
        if not response_text:
            return []
            
        recovered_alphas = []
        logger.info("Attempting to extract partial alphas from malformed response")
        
        # First, try to parse the entire response as JSON - it might be valid despite the error
        try:
            full_data = json.loads(response_text)
            if isinstance(full_data, list):
                # It's a list of alphas
                for item in full_data:
                    if isinstance(item, dict) and all(key in item for key in ["spec", "expression", "metadata", "sim_settings"]):
                        # Fix any missing fields
                        item = self._fix_alpha_format(item, region)
                        recovered_alphas.append(item)
                logger.info(f"Recovered {len(recovered_alphas)} alphas from valid JSON response")
                return recovered_alphas
            elif isinstance(full_data, dict):
                # It might be a single alpha or have a 'strategies' key
                if all(key in full_data for key in ["spec", "expression", "metadata", "sim_settings"]):
                    # It's a single alpha
                    full_data = self._fix_alpha_format(full_data, region)
                    recovered_alphas.append(full_data)
                    logger.info("Recovered 1 alpha from valid JSON response")
                    return recovered_alphas
                elif 'strategies' in full_data and isinstance(full_data['strategies'], list):
                    # It's in the strategies format
                    for item in full_data['strategies']:
                        if isinstance(item, dict):
                            # Convert to our format
                            converted = self._convert_strategies_to_alphas([item], region)
                            recovered_alphas.extend(converted)
                    logger.info(f"Recovered {len(recovered_alphas)} alphas from strategies format")
                    return recovered_alphas
        except Exception as e:
            logger.debug(f"Full response is not valid JSON: {e}")
        
        # Try to find JSON-like structures in the response
        # Look for patterns that might represent individual alphas
        alpha_patterns = [
            r'\{[^{}]*"spec"[^{}]*"expression"[^{}]*"metadata"[^{}]*"sim_settings"[^{}]*\}',
            r'\{[^{}]*"expression"[^{}]*"spec"[^{}]*"metadata"[^{}]*"sim_settings"[^{}]*\}',
            r'\{[^{}]*"metadata"[^{}]*"spec"[^{}]*"expression"[^{}]*"sim_settings"[^{}]*\}'
        ]
        
        for pattern in alpha_patterns:
            matches = re.finditer(pattern, response_text, re.DOTALL)
            for match in matches:
                try:
                    # Extract the potential alpha JSON
                    potential_alpha_str = match.group(0)
                    # Try to fix common JSON issues
                    potential_alpha_str = self._fix_incomplete_json(potential_alpha_str)
                    # Try to parse it
                    potential_alpha = json.loads(potential_alpha_str)
                    
                    # Validate it has the required structure
                    if all(key in potential_alpha for key in ["spec", "expression", "metadata", "sim_settings"]):
                        # Fix any missing fields
                        potential_alpha = self._fix_alpha_format(potential_alpha, region)
                        recovered_alphas.append(potential_alpha)
                        logger.debug(f"Successfully recovered alpha: {potential_alpha.get('spec', 'Unknown')}")
                except Exception as e:
                    logger.debug(f"Failed to recover alpha from pattern match: {e}")
                    continue
        
        # If we couldn't find structured alphas, try a simpler approach
        if not recovered_alphas:
            # Look for expression patterns that might be valid FAST expressions
            expression_pattern = r'[a-zA-Z_][a-zA-Z0-9_]*\([^)]*\)'
            expressions = re.findall(expression_pattern, response_text)
            for expr in expressions:
                try:
                    # Validate the expression
                    validation = self._validate_worldquant_expression(expr)
                    if validation["syntax_ok"]:
                        # Create a minimal alpha structure
                        alpha = {
                            "spec": f"Recovered alpha with expression: {expr}",
                            "expression": expr,
                            "metadata": {
                                "strategy_type": "hybrid",
                                "region": region,
                                "generation": "AI-mixed",
                                "config": {},
                                "constraints": {"whitelist_only": True},
                                "expected_behavior": "Recovered alpha from partial response",
                                "risk_notes": "Minimal metadata due to recovery from malformed response",
                                "validation": validation
                            },
                            "sim_settings": {
                                "neutralization": "industry",
                                "decay": 6,
                                "weighting": "scale",
                                "universe": "TOP3000"
                            }
                        }
                        recovered_alphas.append(alpha)
                        logger.debug(f"Recovered alpha with expression: {expr}")
                except Exception as e:
                    logger.debug(f"Failed to create alpha from expression {expr}: {e}")
                    continue
                    
        logger.info(f"Recovered {len(recovered_alphas)} alphas from partial response")
        return recovered_alphas
    
    def _fix_incomplete_json(self, json_str: str) -> str:
        """
        Attempt to fix common issues in incomplete JSON strings.
        
        Args:
            json_str: Potentially incomplete JSON string
            
        Returns:
            Potentially fixed JSON string
        """
        if not json_str:
            return json_str
            
        # Fix missing commas
        json_str = re.sub(r'("\w+")\s*("\w+")', r'\1, \2', json_str)
        
        # Fix missing closing quotes
        # This is a simple heuristic - in a real implementation, 
        # a proper JSON parser would be needed for robust fixing
        quote_count = json_str.count('"')
        if quote_count % 2 != 0:
            # Try to add a closing quote at the end
            json_str = json_str.rstrip() + '"'
            
        # Fix trailing commas
        json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
        
        return json_str

    def get_available_datasets(self, region: str = "USA", delay: int = 1, universe: str = "TOP3000") -> List[Dict[str, Any]]:
        """
        Get available datasets for alpha generation.
        Uses dynamic fetching when available.
        
        Args:
            region: Market region (USA, CHN, etc.)
            delay: Trading delay in days
            universe: Trading universe (TOP3000, etc.)
        
        Returns:
            List of dataset information
        """
        if self.use_dynamic_whitelist:
            dynamic_datasets = self._fetch_dynamic_datasets(region, delay, universe)
            if dynamic_datasets:
                return dynamic_datasets
        
        # Fallback to static dataset information
        logger.info("Using static dataset information")
        return []
    
    def analyze_operator_coverage(self) -> Dict[str, Any]:
        """
        Analyze operator coverage between comprehensive syntax, dynamic BRAIN, and static lists.
        
        Returns:
            Analysis report with coverage statistics and recommendations
        """
        # Get all operator sets
        comprehensive_ops = set()
        for category in self.whitelisted_operators.values():
            comprehensive_ops.update(category)
        
        dynamic_ops = set(self._fetch_dynamic_operators()) if self.use_dynamic_whitelist else set()
        
        # Static WorldQuant whitelist (conservative)
        static_wq_ops = {
            "rank", "ts_rank", "delta", "ts_mean", "ts_stddev", "decay_linear", 
            "scale", "indneutralize", "correlation", "covariance", "delay", 
            "abs", "signedpower"
        }
        
        # Analysis
        analysis = {
            "comprehensive_count": len(comprehensive_ops),
            "dynamic_count": len(dynamic_ops),
            "static_wq_count": len(static_wq_ops),
            "comprehensive_operators": sorted(comprehensive_ops),
            "dynamic_operators": sorted(dynamic_ops),
            "static_wq_operators": sorted(static_wq_ops)
        }
        
        if dynamic_ops:
            # Operators in comprehensive but not in BRAIN
            missing_from_brain = comprehensive_ops - dynamic_ops
            # Operators in BRAIN but not in comprehensive syntax
            extra_in_brain = dynamic_ops - comprehensive_ops
            # Operators in both
            common_ops = comprehensive_ops & dynamic_ops
            
            analysis.update({
                "missing_from_brain": sorted(missing_from_brain),
                "missing_from_brain_count": len(missing_from_brain),
                "extra_in_brain": sorted(extra_in_brain),
                "extra_in_brain_count": len(extra_in_brain),
                "common_operators": sorted(common_ops),
                "common_count": len(common_ops),
                "brain_coverage_percent": len(common_ops) / len(comprehensive_ops) * 100
            })
            
            # Recommendations
            recommendations = []
            if missing_from_brain:
                recommendations.append(f"Consider removing {len(missing_from_brain)} operators not available in BRAIN")
            if extra_in_brain:
                recommendations.append(f"Consider adding {len(extra_in_brain)} new operators found in BRAIN")
            
            analysis["recommendations"] = recommendations
        
        return analysis

    def save_strategies_to_file(self, strategies: List[Dict], output_path: str = None) -> str:
        """Save generated strategies to a JSON file."""
        
        if output_path is None:
            # Define project root
            project_root = Path(__file__).parents[3]
            timestamp = int(time.time())
            output_path = project_root / "src" / "alpha_generator" / f"generated_alphas_{timestamp}.json"
        
        # Format strategies for output
        formatted_strategies = []
        for i, strategy in enumerate(strategies, 1):
            formatted_strategy = {
                "alpha_id": f"ai_generated_{i:03d}",
                "natural_spec": strategy["natural_spec"],
                "fast_expression": strategy["fast_expression"],
                "metadata": strategy["metadata"],
                "generation_info": strategy.get("generation_info", {})
            }
            
            # Include sim_settings if available (for WorldQuant format)
            if "sim_settings" in strategy:
                formatted_strategy["sim_settings"] = strategy["sim_settings"]
            
            formatted_strategies.append(formatted_strategy)
        
        # Save to file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(formatted_strategies, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved {len(strategies)} strategies to {output_path}")
        return str(output_path)

    def _generate_valid_expression(self, field: str, operator: str, region: str) -> str:
        """
        Generate a valid alpha expression using the given field and operator.
        
        Args:
            field: Data field to use
            operator: Operator to apply
            region: Market region
            
        Returns:
            Valid alpha expression string
        """
        # Updated time window range for better performance
        time_window = random.randint(5, 60)
        
        # Generate expression based on operator type
        if operator in ["ts_delta", "ts_rank", "ts_returns", "ts_std_dev", "ts_zscore", "ts_mean"]:
            return f"{operator}({field}, {time_window})"
        elif operator in ["rank", "zscore", "scale"]:
            if random.choice([True, False]):
                # Nested expression for complexity
                inner_op = random.choice(["ts_delta", "ts_rank", "ts_mean"])
                inner_window = random.randint(5, 30)
                inner_expr = f"{inner_op}({field}, {inner_window})"
                return f"{operator}({inner_expr})"
            else:
                return f"{operator}({field})"
        elif operator in ["correlation", "covariance"]:
            field2 = random.choice([f for f in self._get_available_fields(region) if f != field])
            return f"{operator}({field}, {field2}, {time_window})"
        elif operator in ["decay_linear", "ts_decay_linear"]:
            return f"{operator}({field}, {time_window})"
        elif operator in ["indneutralize"]:
            return f"{operator}({field}, IndClass.industry)"
        else:
            # Fallback for other operators
            return f"{operator}({field})"

def main():
    """Main function to demonstrate the alpha generation system."""
    
    generator = AlphaGenerationEngine()
    
    print("\n" + "="*80)
    print("BRAINIAC AI ALPHA GENERATION SYSTEM")
    print("="*80)
    print("\n1. Traditional AI Generation")
    print("2. WorldQuant FAST EXPRESSION Generation")
    
    choice = input("\nSelect generation method (1 or 2): ").strip()
    
    if choice == "2":
        print("\n" + "="*80)
        print("WORLDQUANT FAST EXPRESSION ALPHA GENERATION")
        print("="*80)
        
        # Generate using WorldQuant prompt
        n_alphas = int(input("Number of alphas to generate (default 10): ") or "10")
        region = input("Region (USA/CHN, default USA): ").strip().upper() or "USA"
        
        strategies = generator.generate_worldquant_alphas(n_alphas, region)
        
        print(f"\nGenerated {len(strategies)} WorldQuant format alphas:")
        print("="*80)
        
        for i, strategy in enumerate(strategies, 1):
            print(f"\n[{i:02d}] {strategy['natural_spec']}")
            print(f"     Expression: {strategy['fast_expression']}")
            print(f"     Type: {strategy['generation_info'].get('concept', 'unknown')}")
            print(f"     Valid: {'✓' if strategy['metadata']['validation']['syntax_ok'] else '✗'}")
            
            if strategy['metadata']['validation']['issues']:
                print(f"     Issues: {'; '.join(strategy['metadata']['validation']['issues'])}")
            
            if 'sim_settings' in strategy:
                sim = strategy['sim_settings']
                print(f"     Simulation: {sim.get('neutralization', 'N/A')} neutralization, decay={sim.get('decay', 'N/A')}")
    
    else:
        print("\n" + "="*80)
        print("TRADITIONAL AI ALPHA GENERATION")
        print("="*80)
        
        # Generate 15 strategies with 40% hybridization rate
        strategies = generator.generate_alphas(n_strategies=15, region="USA", hybridization_rate=0.4)
        
        # Display generated strategies
        print("\nGENERATED ALPHA STRATEGIES")
        print("="*80)
        
        for i, strategy in enumerate(strategies, 1):
            print(f"\nStrategy {i}:")
            print(f"Natural Spec: {strategy['natural_spec']}")
            print(f"Fast Expression: {strategy['fast_expression']}")
            print(f"Validation: {'✓ Valid' if strategy['metadata']['validation']['syntax_ok'] else '✗ Invalid'}")
            
            if strategy['metadata']['validation']['warnings']:
                print(f"Warnings: {'; '.join(strategy['metadata']['validation']['warnings'])}")
            
            if not strategy['metadata']['validation']['syntax_ok']:
                print(f"Issues: {'; '.join(strategy['metadata']['validation']['issues'])}")
            
            print(f"Expected Behavior: {strategy['metadata']['expected_behavior']}")
            print(f"Generation Type: {strategy['generation_info']['type']}")
            
            if strategy['generation_info']['type'] == 'hybrid_strategy':
                print(f"Parent Concepts: {strategy['generation_info']['parent_concepts']}")
                print(f"Hybridization Method: {strategy['generation_info']['hybridization_method']}")
    
    # Save strategies
    output_file = generator.save_strategies_to_file(strategies)
    print(f"\nStrategies saved to: {output_file}")


if __name__ == "__main__":
    main()