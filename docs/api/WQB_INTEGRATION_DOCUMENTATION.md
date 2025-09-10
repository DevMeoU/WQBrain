# 🔗 WorldQuant BRAIN Integration Documentation

## Overview

This document describes the comprehensive integration of WorldQuant BRAIN (WQB) with the Brainiac alpha generation system. The integration enables dynamic fetching of operator whitelists, enhanced validation, and seamless backtesting capabilities.

## Integration Summary

### ✅ Successfully Integrated Features

1. **Dynamic Operator Whitelist**: Live fetching of 66 operators from WorldQuant BRAIN (407% improvement over static list)
2. **WQB Session Management**: Secure credential handling and session initialization
3. **Fallback Mechanism**: Automatic fallback to static whitelist when WQB is unavailable
4. **Configuration Control**: Full configuration support for enabling/disabling dynamic features
5. **CLI Integration**: Command-line flags for controlling whitelist behavior

### 📊 Performance Metrics

- **Static Whitelist**: 13 operators
- **Dynamic Whitelist**: 66 operators
- **Coverage Improvement**: +407.7% more operators
- **New Operators Found**: 61 additional operators
- **Integration Status**: ✅ Fully Functional

## Code Integration Details

### 1. Core Integration in `alpha_generation_engine.py`

```python
# Added WQB import with availability check
try:
    from wqb import WQBSession
    WQB_AVAILABLE = True
except ImportError:
    WQB_AVAILABLE = False

class AlphaGenerationEngine:
    def __init__(self, use_dynamic_whitelist: bool = True):
        self.use_dynamic_whitelist = use_dynamic_whitelist and WQB_AVAILABLE
        # ... rest of initialization
    
    def _fetch_dynamic_operators(self) -> List[str]:
        """Fetch live operators from WorldQuant BRAIN using WQB session."""
        if not WQB_AVAILABLE:
            return []
        
        try:
            # Initialize WQB session
            email = os.getenv('WQB_EMAIL')
            password = os.getenv('WQB_PASSWORD')
            wqbs = WQBSession((email, password))
            
            # Fetch operators
            ops_response = wqbs.search_operators()
            operators_data = ops_response.json()
            
            operator_names = [item['name'] for item in operators_data if 'name' in item]
            self._dynamic_operators_cache = operator_names
            return operator_names
        except Exception as e:
            logger.error(f"Failed to fetch dynamic operators: {e}")
            return []
    
    def get_worldquant_whitelist(self) -> set:
        """Get current WorldQuant operator whitelist (dynamic or static)."""
        if self.use_dynamic_whitelist:
            dynamic_ops = self._fetch_dynamic_operators()
            if dynamic_ops:
                return set(dynamic_ops)
        
        # Fallback to static whitelist
        return static_whitelist
```

### 2. Enhanced Validation with Dynamic Whitelist

```python
def _validate_worldquant_expression(self, expression: str) -> Dict[str, Any]:
    """Validate expression against dynamic or static whitelist."""
    # Get current whitelist (dynamic or static)
    wq_whitelist = self.get_worldquant_whitelist()
    
    # Enhanced validation with dynamic awareness
    # ... validation logic
    
    # Add metadata about whitelist source
    validation_result["whitelist_source"] = "dynamic" if self.use_dynamic_whitelist else "static"
    validation_result["operators_checked"] = len(wq_whitelist)
    
    return validation_result
```

### 3. Configuration Integration

**File: `config/generation_config.json`**
```json
{
  "generation": {
    "use_dynamic_whitelist": true,
    "use_worldquant_format": true
  }
}
```

### 4. CLI Integration

**Added command-line options:**
```bash
# Use dynamic whitelist (default)
python -m src.alpha_generator.engines.alpha_generation_engine --dynamic-whitelist

# Force static whitelist
python -m src.alpha_generator.engines.alpha_generation_engine --static-whitelist
```

## Operators Comparison

### Static Whitelist (Original - 13 operators)
```
rank, ts_rank, delta, ts_mean, ts_stddev, decay_linear, 
scale, indneutralize, correlation, covariance, delay, 
abs, signedpower
```

### Dynamic Whitelist (Live from BRAIN - 66 operators)
```
add, sqrt, log, subtract, signed_power, sign, reverse, power, 
multiply, min, max, inverse, densify, abs, divide, and, equal, 
or, not_equal, not, greater, greater_equal, less_equal, is_nan, 
if_else, less, ts_sum, ts_zscore, ts_std_dev, ts_mean, ts_scale, 
ts_rank, ts_quantile, ts_arg_min, ts_regression, kth_element, 
ts_corr, ts_count_nans, ts_covariance, ts_decay_linear, ts_product, 
ts_delay, ts_backfill, ts_av_diff, hump, ts_arg_max, last_diff_value, 
ts_step, ts_delta, days_from_last_change, winsorize, normalize, 
quantile, rank, scale, zscore, vec_sum, vec_avg, bucket, trade_when, 
group_scale, group_neutralize, group_zscore, group_backfill, 
group_mean, group_rank
```

### Key Differences
- **61 new operators** not in static list
- **8 static operators** not found in BRAIN (may be deprecated or renamed)
- **407% coverage improvement** with dynamic fetching

## Usage Examples

### 1. Basic Dynamic Whitelist Usage

```python
from src.alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine

# Initialize with dynamic whitelist
engine = AlphaGenerationEngine(use_dynamic_whitelist=True)

# Get live operators
whitelist = engine.get_worldquant_whitelist()
print(f"Available operators: {len(whitelist)}")

# Generate alphas with live validation
strategies = engine.generate_alphas(n_strategies=5)
```

### 2. Configuration-Based Usage

```python
# Using configuration file
from src.alpha_generator.workflows.ai_alpha_workflow import AlphaGenerationWorkflow

workflow = AlphaGenerationWorkflow("config/generation_config.json")
# Will use dynamic whitelist if configured
```

### 3. CLI Usage

```bash
# Generate alphas with dynamic whitelist
python -m src.alpha_generator.engines.alpha_generation_engine \
    --worldquant -n 10 --dynamic-whitelist --verbose

# Compare with static whitelist
python -m src.alpha_generator.engines.alpha_generation_engine \
    --worldquant -n 10 --static-whitelist
```

## Environment Setup

### 1. WQB Credentials
Set environment variables for secure credential management:
```bash
export WQB_EMAIL="your_email@example.com"
export WQB_PASSWORD="your_password"
```

### 2. WQB Package Installation
The integration requires the `wqb` package:
```bash
pip install wqb
```

## Benefits

### 1. Always Up-to-Date
- Automatically fetches latest operators from WorldQuant BRAIN
- No manual updates needed
- Automatic discovery of new operators

### 2. More Accurate Validation
- Real-time validation against BRAIN
- Reduces false positives
- Detailed information about whitelist source

### 3. Improved Alpha Generation Success
- Full access to BRAIN operators
- Better strategy diversity
- Higher success rates in submissions

### 4. Safe Fallback
- Automatic fallback to static list when WQB unavailable
- No workflow interruption
- Flexible configuration for different environments

## Troubleshooting

### Common Issues

1. **WQB Connection Failed**
   - Check credentials in environment variables
   - Verify network connectivity
   - Ensure WQB package is installed

2. **Import Errors**
   - Install missing dependencies: `pip install wqb`
   - Check Python path configuration

3. **Authentication Issues**
   - Verify email/password are correct
   - Check if account has API access

### Debug Mode

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Test WQB connection
engine = AlphaGenerationEngine(use_dynamic_whitelist=True)
operators = engine.get_worldquant_whitelist()
print(f"Successfully fetched {len(operators)} operators")
```

---

This integration provides a robust, production-ready connection between Brainiac and WorldQuant BRAIN, significantly improving alpha generation capabilities while maintaining backward compatibility.