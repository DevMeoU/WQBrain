# llm_api_client.py - Unified LLM API client with fallback support
from openai import OpenAI
import random
import requests
import os
from dotenv import load_dotenv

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

from alpha_generator.utils.logger import get_logger
from alpha_generator.utils.api_response_parser import extract_affordable_tokens_from_error

load_dotenv()
logger = get_logger(__name__)

# Support multiple API keys for load balancing
OPENROUTER_API_KEYS = [k.strip() for k in os.environ.get("OPENROUTER_API_KEYS", "").split(",") if k.strip()]
GROQ_API_KEYS = [k.strip() for k in os.environ.get("GROQ_API_KEYS", "").split(",") if k.strip()]
DEEPINFRA_API_KEYS = [k.strip() for k in os.environ.get("DEEPINFRA_API_KEYS", "").split(",") if k.strip()]

# Create multiple clients for load balancing
openrouter_clients = [
    OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key) 
    for key in OPENROUTER_API_KEYS
] if OPENROUTER_API_KEYS else []

groq_clients = [
    OpenAI(base_url="https://api.groq.com/openai/v1", api_key=key)
    for key in GROQ_API_KEYS
] if GROQ_API_KEYS else []

deepinfra_clients = [
    OpenAI(base_url="https://api.deepinfra.com/v1/openai", api_key=key)
    for key in DEEPINFRA_API_KEYS
] if DEEPINFRA_API_KEYS else []

def get_available_free_models():
    """Fetch available free models from OpenRouter's /models endpoint with multiple key support."""
    if not OPENROUTER_API_KEYS:
        logger.debug("No OpenRouter API keys available")
        return []
        
    url = "https://openrouter.ai/api/v1/models"
    
    # Try each API key until one works
    for i, api_key in enumerate(OPENROUTER_API_KEYS):
        headers = {"Authorization": f"Bearer {api_key}"}
        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json().get("data", [])
                free_models = [m["id"] for m in data if m.get("pricing", {}).get("prompt") == 0]
                logger.info(f"Found {len(free_models)} free models using API key {i+1}")
                return free_models
            else:
                logger.warning(f"API key {i+1}: Failed to fetch models from OpenRouter: {response.status_code}")
        except Exception as e:
            logger.warning(f"API key {i+1}: Exception fetching models from OpenRouter: {e}")
            
    # Return fallback models if API calls fail
    fallback_models = [
        "openai/gpt-oss-20b:free",
        "mistralai/Mixtral-8x7B-Instruct-v0.1",
        "google/gemma-7b-it:free",
        "microsoft/DialoGPT-medium",
        "huggingfaceh4/zephyr-7b-beta:free"
    ]
    logger.info(f"Using fallback free models list ({len(fallback_models)} models)")
    return fallback_models

FREE_MODELS = get_available_free_models()

def chat_with_fallback(messages, site_url=None, site_name=None, max_tokens=None):
    """
    Try multiple providers with load balancing: OpenRouter -> Groq -> DeepInfra.
    Uses multiple API keys when available for better reliability.
    Returns (response_text, model_used)
    """
    # Build candidate models with multiple clients
    attempts = []
    
    # Add OpenRouter attempts with load balancing
    if openrouter_clients and FREE_MODELS:
        # Randomize both clients and models for load balancing
        for client in random.sample(openrouter_clients, len(openrouter_clients)):
            # Try openrouter/auto first, then random free models
            models_to_try = ["openrouter/auto"] + random.sample(FREE_MODELS, min(3, len(FREE_MODELS)))
            for model in models_to_try:
                attempts.append(("openrouter", client, model))
    
    # Add Groq attempts with load balancing
    if groq_clients:
        groq_models = ["openai/gpt-oss-120b", "llama3-70b-8192", "llama3-8b-8192"]
        for client in random.sample(groq_clients, len(groq_clients)):
            for model in groq_models[:2]:  # Try top 2 models per client
                attempts.append(("groq", client, model))
    
    # Add DeepInfra attempts with load balancing
    if deepinfra_clients:
        deepinfra_models = ["mistralai/Mixtral-8x22B-Instruct-v0.1", "meta-llama/Meta-Llama-3-70B"]
        for client in random.sample(deepinfra_clients, len(deepinfra_clients)):
            for model in deepinfra_models[:2]:  # Try top 2 models per client
                attempts.append(("deepinfra", client, model))
    
    # Randomize attempts for better load distribution
    random.shuffle(attempts)
    
    for provider, client, model in attempts:
        try:
            extra = {}
            if max_tokens:
                extra["max_tokens"] = max_tokens
                
            # Special handling for OpenRouter
            if provider == "openrouter":
                extra["extra_headers"] = {
                    "HTTP-Referer": site_url or "http://localhost",
                    "X-Title": site_name or "AlphaGenerator",
                }
            
            completion = client.chat.completions.create(
                model=model,
                messages=messages,
                **extra
            )
            response_text = completion.choices[0].message.content
            model_identifier = f"{provider}:{model}"
            logger.info(f"Successfully used model: {model_identifier}")
            return response_text, model_identifier
            
        except Exception as e:
            msg = str(e)
            logger.warning(f"[{provider}] Model {model} failed: {msg}")
            
            # Check for rate limiting or token issues
            if "rate limit" in msg.lower() or "quota" in msg.lower():
                logger.warning(f"[{provider}] Rate limit hit for {model}, continuing to next")
            
            # Log affordable tokens if available
            afford = extract_affordable_tokens_from_error(msg)
            if afford:
                logger.warning(f"[{provider}] Affordable tokens: {afford}. Consider reducing max_tokens to <= {afford}")
            continue
    
    # If all attempts failed
    providers_tried = list(set([attempt[0] for attempt in attempts]))
    raise RuntimeError(f"All models and fallbacks failed. Tried providers: {', '.join(providers_tried)}")
