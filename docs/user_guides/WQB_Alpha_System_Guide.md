# 🚀 WorldQuant BRAIN Alpha Generation System

> **Note**: This guide has been consolidated into the main [User Guide](../USER_GUIDE.md#worldquant-brain-integration). 
> This file is kept for reference but may be outdated.

**For current documentation, please refer to:**
- [Main User Guide](../USER_GUIDE.md)
- [API Reference](../api/API_REFERENCE.md)
- [WQB Integration Documentation](../api/WQB_INTEGRATION_DOCUMENTATION.md)

---

# Original Content (May be Outdated)

A comprehensive Python system for automated alpha generation, backtesting, and performance analysis using the WorldQuant BRAIN platform.

## 🎯 System Overview

This system provides three main modules:

1. **🤖 Auto Alpha Generator & Tester** - WQB connection, operator fetching, alpha generation, backtesting
2. **📊 Alpha Performance Dashboard** - Results analysis, top performers, field usage statistics
3. **🔍 Idea Filter** - Duplicate removal, performance filtering, validation

## ✅ Requirements

- **Python 3.11+**
- WorldQuant BRAIN account
- OpenAI API key
- Windows/Linux/macOS

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the system files
cd path/to/alpha_system

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.template .env

# Edit .env with your credentials
# - WQB_EMAIL=your_email@example.com
# - WQB_PASSWORD=your_password
# - OPENAI_API_KEY=your_openai_api_key
```

### 3. Create Configuration

```bash
# Generate sample configuration
python main.py --create-config

# Copy and customize
cp config_sample.json config.json
```

### 4. Run the System

```bash
# Full pipeline (generation + backtesting + analysis)
python main.py --mode full --n-alphas 50 --region USA

# Generation only
python main.py --mode generation --n-alphas 100

# Backtest existing alphas
python main.py --mode backtest --input-file generation_results_20241223_143021.json

# Analysis only
python main.py --mode analysis --results-file backtest_results_20241223_150315.json

# Monitoring mode
python main.py --mode monitor --monitor-interval 3600
```

## 📁 System Architecture

```
alpha_system/
├── main.py                    # Main pipeline orchestrator
├── config.py                  # Configuration management
├── logger_config.py           # Logging setup
├── alpha_generator.py         # Auto Alpha Generator & Tester
├── performance_dashboard.py   # Performance Dashboard
├── idea_filter.py            # Idea Filter
├── requirements.txt          # Dependencies
├── .env.template            # Environment variables template
├── config_sample.json       # Sample configuration
└── README.md               # This file
```

## 🔧 Configuration

### Environment Variables (.env)

```bash
# WorldQuant BRAIN
WQB_EMAIL=your_email@example.com
WQB_PASSWORD=your_password
WQB_USE_DYNAMIC_WHITELIST=true

# OpenAI
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4

# System settings
LOG_LEVEL=INFO
DASHBOARD_ENABLE_WEB=false
```

### Configuration File (config.json)

```json
{
  "wqb": {
    "email": "your_email@example.com",
    "password": "your_password",
    "use_dynamic_whitelist": true,
    "cache_operators": true,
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
    "remove_duplicates": true,
    "validate_syntax": true
  },
  "dashboard": {
    "enable_web": false,
    "port": 8501,
    "auto_refresh": true,
    "refresh_interval": 30
  }
}
```

## 🎯 Usage Examples

### Basic Alpha Generation

```python
from main import AlphaSystemPipeline

# Initialize system
system = AlphaSystemPipeline("config.json")

# Generate 50 alphas
results = await system.run_generation_only(n_alphas=50, region="USA")
print(f"Generated {results['total_filtered']} unique alphas")
```

### Full Pipeline with Analysis

```python
# Run complete pipeline
results = await system.run_full_pipeline(n_alphas=100, region="USA")

print(f"Pipeline Results:")
print(f"- Generated: {results['total_generated']} alphas")
print(f"- Backtested: {results['total_backtested']} alphas") 
print(f"- Best Sharpe: {results['best_sharpe']:.3f}")
print(f"- Average Fitness: {results['avg_fitness']:.3f}")
```

### Individual Module Usage

```python
from alpha_generator import AutoAlphaGenerator
from performance_dashboard import PerformanceDashboard
from idea_filter import IdeaFilter
from config import Config

# Initialize configuration
config = Config("config.json")

# Use individual modules
generator = AutoAlphaGenerator(config)
dashboard = PerformanceDashboard(config)
filter_system = IdeaFilter(config)

# Generate alphas
alphas = await generator.generate_alphas_async(n_alphas=20)

# Filter duplicates
unique_alphas = await filter_system.filter_alphas_async(alphas)

# Backtest
results = await generator.backtest_alphas_async(unique_alphas)

# Analyze performance
await dashboard.generate_performance_report(results)
```

## 📊 Output Files

The system generates several types of output files:

### Generation Results
```json
{
  "generation_timestamp": "20241223_143021",
  "total_generated": 100,
  "total_filtered": 85,
  "region": "USA",
  "alphas": [...]
}
```

### Backtest Results
```json
{
  "backtest_timestamp": "20241223_150315", 
  "total_backtested": 85,
  "region": "USA",
  "performance_summary": {...},
  "best_sharpe": 1.234,
  "alphas": [
    {
      "expression": "rank(ts_mean(close, 20))",
      "sharpe_ratio": 1.234,
      "fitness": 0.856,
      "turnover": 0.234,
      "returns": 0.156
    }
  ]
}
```

### Performance Reports
- **Console reports** with Rich formatting
- **CSV exports** for detailed analysis
- **JSON summaries** for programmatic access
- **Optional web dashboard** (Streamlit)

## 🚀 Advanced Features

### Dynamic Operator Whitelist

The system automatically fetches the latest operators from WorldQuant BRAIN:

```python
# Dynamic operators (live from BRAIN)
generator = AutoAlphaGenerator(config, use_dynamic_whitelist=True)
operators = generator.get_available_operators()
print(f"Found {len(operators)} operators from BRAIN")
```

### Concurrent Backtesting

```python
# Backtest multiple alphas concurrently
results = await generator.backtest_alphas_async(
    alphas, 
    concurrent_limit=5,  # Process 5 alphas simultaneously
    timeout=600         # 10 minute timeout per alpha
)
```

### Performance Filtering

```python
# Filter by performance criteria
high_performance = filter_system.filter_by_performance(
    results,
    min_sharpe=1.0,
    max_turnover=0.5,
    min_fitness=0.5
)
```

### Similarity Detection

```python
# Remove similar alphas
unique_alphas = await filter_system.remove_duplicates_async(
    alphas,
    similarity_threshold=0.85  # 85% similarity threshold
)
```

## 🔧 Command Line Interface

### Full Pipeline
```bash
python main.py --mode full --n-alphas 100 --region USA
```

### Generation Only
```bash
python main.py --mode generation --n-alphas 50 --region CHN
```

### Backtest Existing
```bash
python main.py --mode backtest --input-file results.json --region USA
```

### Analysis Only
```bash
python main.py --mode analysis --results-file backtest_results.json
```

### Monitoring Mode
```bash
python main.py --mode monitor --monitor-interval 1800  # Check every 30 minutes
```

### Configuration
```bash
python main.py --create-config                    # Create sample config
python main.py --config custom_config.json        # Use custom config
```

## 📊 Performance Monitoring

### System Health Checks

The monitoring mode provides:
- **WQB connection status**
- **OpenAI API availability** 
- **System resource usage**
- **Operator updates detection**

### Performance Metrics

The dashboard tracks:
- **Sharpe ratios** and risk-adjusted returns
- **Turnover** and trading costs
- **Fitness scores** and alpha quality
- **Expression complexity** and operator usage
- **Regional performance** comparisons

## 🛠️ Troubleshooting

### Common Issues

1. **WQB Connection Failed**
   ```bash
   # Check credentials in .env
   WQB_EMAIL=correct_email@example.com
   WQB_PASSWORD=correct_password
   ```

2. **OpenAI API Errors**
   ```bash
   # Verify API key
   OPENAI_API_KEY=sk-...correct_key
   ```

3. **Memory Issues**
   ```bash
   # Reduce concurrent limit
   BACKTEST_CONCURRENT_LIMIT=2
   ```

4. **Timeout Errors**
   ```bash
   # Increase timeouts
   GENERATION_TIMEOUT=600
   BACKTEST_TIMEOUT=900
   ```

### Debug Mode

```bash
# Enable debug logging
DEBUG_MODE=true
LOG_LEVEL=DEBUG
python main.py --mode full --n-alphas 10
```

### Performance Optimization

1. **Use dynamic whitelist** for better operator coverage
2. **Adjust batch sizes** based on your system resources
3. **Enable caching** for faster repeated operations
4. **Use concurrent backtesting** for faster processing

## 📈 Results Interpretation

### Sharpe Ratio
- **> 1.0**: Excellent alpha
- **0.5-1.0**: Good alpha
- **< 0.5**: Poor alpha

### Fitness Score
- **> 0.5**: High quality
- **0.2-0.5**: Medium quality
- **< 0.2**: Low quality

### Turnover
- **< 0.5**: Low trading costs
- **0.5-1.0**: Medium trading costs
- **> 1.0**: High trading costs

## 🤝 Contributing

1. Follow PEP 8 style guidelines
2. Add type hints to all functions
3. Include comprehensive docstrings
4. Add unit tests for new features
5. Update documentation

## 📄 License

This project is provided as-is for educational and research purposes.

## 🔗 Related Resources

- [WorldQuant BRAIN Documentation](https://brain.worldquant.com)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [FAST Expression Language Guide](https://brain.worldquant.com/docs)

---

**Happy Alpha Hunting! 🎯**