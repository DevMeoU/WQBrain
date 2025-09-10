# 📖 Brainiac User Guide

**Complete User Guide for the Brainiac Quantitative Alpha Generation Platform**

This comprehensive guide covers everything you need to know to use the Brainiac system effectively, from initial setup to advanced features.

## 📋 Table of Contents

1. [System Overview](#system-overview)
2. [Installation & Setup](#installation--setup)
3. [Configuration](#configuration)
4. [Basic Usage](#basic-usage)
5. [Advanced Features](#advanced-features)
6. [WorldQuant BRAIN Integration](#worldquant-brain-integration)
7. [Automated Workflows](#automated-workflows)
8. [Troubleshooting](#troubleshooting)
9. [Best Practices](#best-practices)

---

## 🌟 System Overview

Brainiac is a comprehensive quantitative alpha generation platform that:

- **Generates Trading Strategies**: AI-powered alpha creation from research papers and financial concepts
- **Integrates with WorldQuant BRAIN**: Seamless backtesting and validation
- **Supports Multiple Input Types**: PDFs, text strategies, and AI-generated concepts
- **Provides Full Pipeline**: From research to deployment-ready alphas

### Key Components

- **Alpha Generation Engines**: Core AI-driven strategy creation
- **Input Processors**: Handle PDFs, text files, and various data formats
- **WorldQuant BRAIN System**: Professional backtesting integration
- **Automated Workflows**: End-to-end pipeline automation

---

## 🚀 Installation & Setup

### Prerequisites

- **Python 3.11+** (recommended)
- WorldQuant BRAIN account (for backtesting)
- API keys for LLM providers (OpenAI, Groq, DeepInfra, OpenRouter)

### Installation Steps

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd Brainiac
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv .venv
   
   # On Windows
   .venv\Scripts\activate
   
   # On Linux/macOS  
   source .venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify Installation**
   ```bash
   python scripts/maintenance/validate_refactoring.py
   ```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# WorldQuant BRAIN (optional, for backtesting)
WQB_EMAIL=your_email@example.com
WQB_PASSWORD=your_password

# LLM API Keys (at least one required)
OPENAI_API_KEY=your_openai_key
GROQ_API_KEYS=your_groq_key_1,your_groq_key_2
DEEPINFRA_API_KEYS=your_deepinfra_key_1,your_deepinfra_key_2  
OPENROUTER_API_KEYS=your_openrouter_key_1,your_openrouter_key_2

# Optional: PDF Processing
LLAMA_PARSE_API_KEYS=your_llama_parse_key

# System Settings
LOG_LEVEL=INFO
```

### Configuration Files

The system uses two main configuration files:

#### 1. WQB System Configuration (`config/wqb_system_config_sample.json`)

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
    "timeout": 300
  }
}
```

#### 2. Generation Configuration (`config/generation_config.json`)

```json
{
  "generation": {
    "default_batch_size": 20,
    "max_strategies_per_batch": 50,
    "hybridization_rate": 0.3,
    "default_region": "USA",
    "default_themes": [
      "momentum", "mean_reversion", "volatility", "volume", "value"
    ]
  },
  "validation": {
    "syntax_validation": true,
    "similarity_threshold": 0.85,
    "min_complexity_score": 0.1
  }
}
```

---

## 🎯 Basic Usage

### 1. Generate Alphas from Concepts

```python
from src.alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine

# Initialize engine
engine = AlphaGenerationEngine(use_dynamic_whitelist=True)

# Generate alphas
alphas = engine.generate_alphas(
    n_strategies=10,
    region="USA",
    themes=["momentum", "volatility"]
)

# Review results
for alpha in alphas:
    print(f"Strategy: {alpha['natural_spec']}")
    print(f"Expression: {alpha['fast_expression']}")
    print(f"Valid: {alpha['metadata']['validation']['syntax_ok']}")
    print("---")
```

### 2. Process Research Papers

```python
# Place PDF files in data/raw/pdfs/
# Run the processor
from src.alpha_generator.processors.research_paper_processor import research_main
import asyncio

asyncio.run(research_main(concurrency=4))
```

### 3. Process Text Strategies

```python
# Place text files in data/raw/strategies/
# Run the processor  
from src.alpha_generator.processors.text_strategy_processor import strategies_main
import asyncio

asyncio.run(strategies_main())
```

### 4. Using the Main Pipeline

```python
# Run the complete pipeline
python run_brainiac.py
```

---

## 🔬 Advanced Features

### WorldQuant BRAIN Integration

The system provides enhanced integration with WorldQuant BRAIN:

```python
from src.wqb_system.integration import BrainiacWQBIntegration

# Initialize WQB integration
wqb = BrainiacWQBIntegration("config/wqb_system_config_sample.json")

# Generate enhanced alphas with WQB validation
alphas = await wqb.generate_enhanced_alphas(
    n_alphas=20,
    region="USA",
    themes=["momentum", "volatility"]
)

# Check integration status
status = wqb.get_integration_status()
print(f"WQB Connection: {status['connected']}")
print(f"Available Operators: {len(status['operators'])}")
```

### Automated Workflow Management

```python
from src.alpha_generator.workflows.ai_alpha_workflow import AlphaGenerationWorkflow

# Initialize workflow
workflow = AlphaGenerationWorkflow()

# Generate daily batch
results = workflow.generate_daily_batch(
    region="USA",
    use_worldquant_format=True
)

print(f"Generated {results['total_generated']} alphas")
print(f"Valid: {results['valid_count']}")
```

### Batch Processing

```python
# Process multiple files simultaneously
import asyncio
from src.alpha_generator.processors.research_paper_processor import research_main

# Process with custom concurrency
await research_main(concurrency=8)
```

---

## 🤖 Automated Workflows

### Watchdog Mode (Continuous Processing)

The system can run continuously, monitoring for new files:

```python
# Implementation example for watchdog mode
import time
from pathlib import Path
from src.alpha_generator.workflows.ai_alpha_workflow import AlphaGenerationWorkflow

def run_watchdog():
    workflow = AlphaGenerationWorkflow()
    
    while True:
        try:
            # Check for new input files
            # Process any new PDFs or strategies
            # Generate alphas if needed
            results = workflow.generate_daily_batch()
            
            print(f"Processed batch: {results['total_generated']} alphas")
            
            # Wait before next cycle
            time.sleep(300)  # 5 minutes
            
        except Exception as e:
            print(f"Error in watchdog cycle: {e}")
            time.sleep(60)  # Wait 1 minute on error
```

### Scheduled Generation

```python
# Set up scheduled alpha generation
from src.alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine

def scheduled_generation():
    engine = AlphaGenerationEngine()
    
    # Generate different themed alphas daily
    themes_rotation = [
        ["momentum", "technical"],
        ["mean_reversion", "statistical"], 
        ["volatility", "risk"],
        ["value", "fundamental"],
        ["volume", "liquidity"]
    ]
    
    import datetime
    day_index = datetime.datetime.now().weekday()
    today_themes = themes_rotation[day_index % len(themes_rotation)]
    
    alphas = engine.generate_alphas(
        n_strategies=20,
        themes=today_themes
    )
    
    return alphas
```

---

## 🛠️ Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Ensure you're in the project root
cd /path/to/Brainiac

# Verify path setup
python -c "from src.utils.path_setup import standard_setup; standard_setup()"
```

#### 2. API Connection Issues
```python
# Test API connections
from src.alpha_generator.utils.llm_api_client import chat_with_fallback

try:
    response, model = chat_with_fallback([
        {"role": "user", "content": "Hello"}
    ])
    print(f"Connection successful with {model}")
except Exception as e:
    print(f"Connection failed: {e}")
```

#### 3. WorldQuant BRAIN Issues
```python
# Test WQB connection
from src.wqb_system.integration import BrainiacWQBIntegration

try:
    wqb = BrainiacWQBIntegration()
    status = wqb.get_integration_status()
    print(f"WQB Status: {status}")
except Exception as e:
    print(f"WQB connection failed: {e}")
```

#### 4. Validation Failures
```bash
# Run comprehensive validation
python scripts/maintenance/validate_refactoring.py
```

### Log Analysis

The system provides comprehensive logging:

```bash
# Check logs for errors
tail -f logs/alpha_generation/generation.log
tail -f logs/wqb_system/wqb.log
tail -f logs/errors/error.log
```

---

## 🏆 Best Practices

### 1. API Key Management

- **Rotate Keys Regularly**: Use multiple API keys and rotate them
- **Monitor Usage**: Track API usage to avoid limits
- **Secure Storage**: Never commit API keys to version control

### 2. Alpha Generation

- **Start Small**: Begin with 10-20 alphas to understand the system
- **Theme Diversification**: Use different themes for better coverage
- **Validation First**: Always validate alphas before backtesting

### 3. Performance Optimization

- **Batch Processing**: Process multiple files simultaneously
- **Caching**: Enable caching for operator whitelists
- **Monitoring**: Use monitoring mode for continuous operation

### 4. WorldQuant BRAIN Usage

- **Rate Limiting**: Respect WQB rate limits
- **Session Management**: Reuse sessions when possible
- **Result Monitoring**: Check backtest results regularly

### 5. File Organization

```
data/
├── raw/
│   ├── pdfs/           # Input PDF files
│   ├── strategies/     # Input text strategies
│   └── concepts/       # Financial concepts
├── processed/
│   ├── alphas/        # Generated alphas
│   └── extracts/      # Processed content
└── results/           # Final results
```

---

## 📊 Performance Monitoring

### System Metrics

```python
# Monitor generation performance
from src.alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine

engine = AlphaGenerationEngine()
operators = engine.get_worldquant_whitelist()

print(f"Available operators: {len(operators)}")
print(f"System ready: {len(operators) > 0}")
```

### Result Analysis

```python
# Analyze generated alphas
import json
from pathlib import Path

results_dir = Path("data/processed/alphas")
total_alphas = 0
valid_alphas = 0

for file in results_dir.glob("*.json"):
    with open(file) as f:
        data = json.load(f)
        total_alphas += len(data)
        valid_alphas += sum(1 for alpha in data 
                          if alpha['metadata']['validation']['syntax_ok'])

print(f"Total alphas: {total_alphas}")
print(f"Valid alphas: {valid_alphas}")
print(f"Success rate: {valid_alphas/total_alphas*100:.1f}%")
```

---

## 📞 Support & Resources

### Documentation Links

- **[API Reference](api/API_REFERENCE.md)**: Complete API documentation
- **[Architecture](architecture/PROJECT_ARCHITECTURE.md)**: System architecture details
- **[Development](development/REFACTORING_STATUS.md)**: Development status and changes

### Getting Help

1. **Check Logs**: Review system logs for error details
2. **Run Validation**: Use the validation script to check system health
3. **Review Configuration**: Ensure all configuration files are properly set
4. **Test Connections**: Verify API connections are working

### Version Information

- **Current Version**: 2.1.0
- **Python Requirement**: 3.11+
- **Last Updated**: After comprehensive refactoring

---

This guide covers the essential aspects of using the Brainiac system. For detailed technical information, refer to the API documentation and architecture guides.