# 📡 Brainiac API Documentation

## 📋 **Table of Contents**
1. [Alpha Generation Engine API](#alpha-generation-engine-api)
2. [WorldQuant BRAIN Integration API](#worldquant-brain-integration-api)
3. [Processor APIs](#processor-apis)
4. [Workflow APIs](#workflow-apis)
5. [Utility APIs](#utility-apis)
6. [Configuration API](#configuration-api)
7. [Error Handling](#error-handling)

---

## 🚀 **Alpha Generation Engine API**

### **AlphaGenerationEngine**

The core engine for AI-driven alpha generation with financial concepts.

#### **Constructor**
```python
AlphaGenerationEngine(use_dynamic_whitelist: bool = True)
```

**Parameters:**
- `use_dynamic_whitelist` (bool): Enable dynamic operator fetching from WorldQuant BRAIN

**Example:**
```python
engine = AlphaGenerationEngine(use_dynamic_whitelist=True)
```

#### **generate_alphas()**
```python
def generate_alphas(
    self,
    n_strategies: int,
    region: str = "USA",
    hybridization_rate: float = 0.3,
    themes: Optional[List[str]] = None
) -> List[Dict[str, Any]]
```

**Parameters:**
- `n_strategies` (int): Number of alpha strategies to generate
- `region` (str): Target region ("USA", "CHN", "JPN", etc.)
- `hybridization_rate` (float): Percentage of hybrid strategies (0.0-1.0)
- `themes` (List[str], optional): Financial concepts to focus on

**Returns:**
- `List[Dict[str, Any]]`: Generated alpha strategies with metadata

**Example:**
```python
alphas = engine.generate_alphas(
    n_strategies=10,
    region="USA", 
    hybridization_rate=0.4,
    themes=["momentum", "mean_reversion"]
)

for alpha in alphas:
    print(f"Natural Spec: {alpha['natural_spec']}")
    print(f"Expression: {alpha['fast_expression']}")
    print(f"Valid: {alpha['metadata']['validation']['syntax_ok']}")
```

#### **generate_worldquant_alphas()**
```python
def generate_worldquant_alphas(
    self,
    n_strategies: int,
    region: str = "USA",
    theme: Optional[str] = None
) -> List[Dict[str, Any]]
```

**Parameters:**
- `n_strategies` (int): Number of WorldQuant-compatible alphas to generate
- `region` (str): Target region for alpha generation
- `theme` (str, optional): Specific financial theme to focus on

**Returns:**
- `List[Dict[str, Any]]`: WorldQuant BRAIN compatible alpha strategies

**Example:**
```python
wq_alphas = engine.generate_worldquant_alphas(
    n_strategies=5,
    region="USA",
    theme="momentum"
)

for alpha in wq_alphas:
    print(f"FAST Expression: {alpha['fast_expression']}")
    print(f"Validation: {alpha['metadata']['validation']}")
```

#### **get_worldquant_whitelist()**
```python
def get_worldquant_whitelist(self) -> set
```

**Returns:**
- `set`: Available operators (dynamic from BRAIN or static fallback)

**Example:**
```python
operators = engine.get_worldquant_whitelist()
print(f"Available operators: {sorted(operators)}")
```

#### **validate_expression()**
```python
def _validate_worldquant_expression(self, expression: str) -> Dict[str, Any]
```

**Parameters:**
- `expression` (str): FAST expression to validate

**Returns:**
- `Dict[str, Any]`: Validation results with syntax status and issues

**Example:**
```python
validation = engine._validate_worldquant_expression("rank(close)")
print(f"Valid: {validation['syntax_ok']}")
print(f"Issues: {validation['issues']}")
```

---

## 🧠 **WorldQuant BRAIN Integration API**

### **BrainiacWQBIntegration**

Enhanced integration with WorldQuant BRAIN platform.

#### **Constructor**
```python
BrainiacWQBIntegration(config_file: Optional[str] = None)
```

**Parameters:**
- `config_file` (str, optional): Path to WQB configuration file

#### **generate_enhanced_alphas()**
```python
async def generate_enhanced_alphas(
    self,
    n_alphas: int = 50,
    region: str = "USA", 
    themes: Optional[List[str]] = None
) -> List[Dict[str, Any]]
```

**Parameters:**
- `n_alphas` (int): Number of alphas to generate
- `region` (str): Target region
- `themes` (List[str], optional): Financial themes to use

**Returns:**
- `List[Dict[str, Any]]`: Enhanced alphas with WQB validation

**Example:**
```python
integration = BrainiacWQBIntegration()
alphas = await integration.generate_enhanced_alphas(
    n_alphas=20,
    region="USA",
    themes=["momentum", "volatility"]
)
```

#### **get_dynamic_operators()**
```python
def get_dynamic_operators(self) -> List[str]
```

**Returns:**
- `List[str]`: Live operators from WorldQuant BRAIN

#### **get_integration_status()**
```python
def get_integration_status(self) -> Dict[str, Any]
```

**Returns:**
- `Dict[str, Any]`: Current integration status and metrics

---

## 🔄 **Processor APIs**

### **ResearchPaperProcessor**

Process PDF research papers to extract alpha strategies.

#### **research_main()**
```python
async def research_main(concurrency: int = 4) -> None
```

**Parameters:**
- `concurrency` (int): Number of concurrent PDF processing tasks

**Processes all PDFs in `data/raw/pdfs/` and outputs to `data/processed/alphas/`**

### **TextStrategyProcessor**

Convert text strategy descriptions to alpha expressions.

#### **strategies_main()**
```python
async def strategies_main() -> None
```

**Processes all text files in `data/raw/strategies/` and outputs to `data/processed/alphas/`**

---

## 🔧 **Workflow APIs**

### **AlphaGenerationWorkflow**

Automated workflow for alpha generation and management.

#### **Constructor**
```python
AlphaGenerationWorkflow(config_path: str = None)
```

#### **generate_daily_batch()**
```python
def generate_daily_batch(
    self,
    region: str = "USA",
    use_worldquant_format: bool = False
) -> Dict[str, Any]
```

**Parameters:**
- `region` (str): Target region for generation
- `use_worldquant_format` (bool): Use WorldQuant BRAIN format

**Returns:**
- `Dict[str, Any]`: Batch generation results with validation metrics

### **AlphaConsolidator**

Consolidate alpha files for simulation submission.

#### **consolidate_alphas()**
```python
def consolidate_alphas() -> bool
```

**Returns:**
- `bool`: Success status of consolidation

**Consolidates all `.alphas.json` files into a single `alphas.jsonl` file**

---

## 🛠️ **Utility APIs**

### **LLMAPIClient**

Multi-provider LLM client with fallback support.

#### **chat_with_fallback()**
```python
def chat_with_fallback(
    messages: List[Dict[str, str]],
    site_url: Optional[str] = None,
    site_name: Optional[str] = None,
    max_tokens: Optional[int] = None
) -> Tuple[str, str]
```

**Parameters:**
- `messages` (List[Dict]): OpenAI-format conversation messages
- `site_url` (str, optional): Referer URL for OpenRouter
- `site_name` (str, optional): Application name
- `max_tokens` (int, optional): Maximum response tokens

**Returns:**
- `Tuple[str, str]`: (response_text, model_used)

**Example:**
```python
messages = [{"role": "user", "content": "Generate a momentum alpha"}]
response, model = chat_with_fallback(messages, max_tokens=1000)
print(f"Model used: {model}")
print(f"Response: {response}")
```

### **APIResponseParser**

Parse and validate API responses.

#### **parse_json_from_text_or_raise()**
```python
def parse_json_from_text_or_raise(text: str) -> Dict[str, Any]
```

**Parameters:**
- `text` (str): Text containing JSON response

**Returns:**
- `Dict[str, Any]`: Parsed JSON object

**Raises:**
- `ValueError`: If JSON parsing fails

---

## ⚙️ **Configuration API**

### **WQBConfig**

Configuration management for WorldQuant BRAIN system.

#### **Constructor**
```python
WQBConfig(config_file: Optional[str] = None)
```

#### **get()**
```python
def get(self, key: str, default: Any = None) -> Any
```

**Parameters:**
- `key` (str): Dot-separated configuration key (e.g., "wqb.email")
- `default` (Any): Default value if key not found

**Returns:**
- `Any`: Configuration value

**Example:**
```python
config = WQBConfig("config.json")
email = config.get("wqb.email")
batch_size = config.get("generation.batch_size", 10)
```

#### **get_wqb_credentials()**
```python
def get_wqb_credentials(self) -> Tuple[str, str]
```

**Returns:**
- `Tuple[str, str]`: (email, password) for WorldQuant BRAIN

#### **get_openai_config()**
```python
def get_openai_config(self) -> Dict[str, Any]
```

**Returns:**
- `Dict[str, Any]`: OpenAI API configuration

---

## ❌ **Error Handling**

### **Common Exceptions**

#### **AlphaGenerationError**
```python
class AlphaGenerationError(Exception):
    """Raised when alpha generation fails"""
    pass
```

#### **ValidationError**
```python
class ValidationError(Exception):
    """Raised when alpha validation fails"""
    pass
```

#### **WQBConnectionError**
```python
class WQBConnectionError(Exception):
    """Raised when WorldQuant BRAIN connection fails"""
    pass
```

### **Error Response Format**
```json
{
  "error": true,
  "message": "Human readable error message",
  "error_type": "ValidationError",
  "details": {
    "expression": "invalid_expression",
    "issues": ["Unknown operator: invalid_function"]
  }
}
```

### **Best Practices**

#### **Exception Handling**
```python
try:
    alphas = engine.generate_alphas(n_strategies=10)
except AlphaGenerationError as e:
    logger.error(f"Generation failed: {e}")
    # Handle gracefully
except Exception as e:
    logger.exception("Unexpected error occurred")
    # Log and re-raise
```

#### **Validation Checking**
```python
# Always check validation status
for alpha in alphas:
    if alpha['metadata']['validation']['syntax_ok']:
        # Process valid alpha
        pass
    else:
        # Handle invalid alpha
        issues = alpha['metadata']['validation']['issues']
        logger.warning(f"Invalid alpha: {issues}")
```

#### **Async Operation Handling**
```python
# Proper async usage
try:
    alphas = await integration.generate_enhanced_alphas(n_alphas=10)
except asyncio.TimeoutError:
    logger.error("Operation timed out")
except Exception as e:
    logger.exception(f"Async operation failed: {e}")
```

---

## 🔗 **Integration Examples**

### **Complete Workflow Example**
```python
import asyncio
from alpha_generator.engines.alpha_generation_engine import AlphaGenerationEngine
from wqb_system.integration import BrainiacWQBIntegration

async def complete_alpha_workflow():
    # Initialize systems
    engine = AlphaGenerationEngine(use_dynamic_whitelist=True)
    wqb_integration = BrainiacWQBIntegration()
    
    # Generate base alphas
    base_alphas = engine.generate_alphas(n_strategies=20, region="USA")
    
    # Enhance with WQB integration
    enhanced_alphas = await wqb_integration.generate_enhanced_alphas(
        n_alphas=10, 
        region="USA"
    )
    
    # Combine and validate
    all_alphas = base_alphas + enhanced_alphas
    valid_alphas = [
        alpha for alpha in all_alphas 
        if alpha['metadata']['validation']['syntax_ok']
    ]
    
    print(f"Generated {len(all_alphas)} total alphas")
    print(f"Valid alphas: {len(valid_alphas)}")
    
    return valid_alphas

# Run the workflow
alphas = asyncio.run(complete_alpha_workflow())
```

This API documentation provides comprehensive coverage of all major interfaces and methods in the Brainiac system, enabling developers to effectively integrate and extend the platform.