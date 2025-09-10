import os
import json
from dotenv import load_dotenv
from .llm_api_client import chat_with_fallback
from .logger import get_logger
from .api_response_parser import parse_json_from_text_or_raise

logger = get_logger(__name__)

# Load environment variables
load_dotenv()

# Classification map (unchanged)
map = {
    "fundamental": ["industry"],
    "analyst": ["industry"],
    "model": ["industry", "subindustry", "sector", "market"],
    "news": ["subindustry"],
    "price-volume": ["market", "sector"],
    "social-media": ["industry", "subindustry"],
    "sentiment": ["industry", "subindustry"],
    "earnings": ["industry"],
    "macro": ["market", "sector", "industry"],
}

def generate_neutralization_prompt(alpha, max_tokens=50000):
    # Truncate alpha content to fit within token limits
    # Ensure we always work with string content
    alpha_content = alpha.get("description") or alpha.get("code") or json.dumps(alpha, ensure_ascii=False)
    if len(alpha_content.split()) > max_tokens:
        alpha_content = ' '.join(alpha_content.split()[:max_tokens]) + ' [truncated]'

    prompt = f"""
You are an AI assistant tasked with analyzing a financial alpha and the datasets used in it and providing ONLY and ONLY a JSON object of classifying the financial alpha into one of a few categories.

Your task is to thoroughly review the alpha given deliated by [ALPHA]:

[ALPHA]
{alpha_content}
[ALPHA]

You need to categorize it into one of the following categories, in the format {'{"category": "<category>"}'}:
{map.keys()}

Please write the JSON object ONLY below:
"""
    return prompt.strip()


def truncate_contents(contents, max_tokens):
    truncated_contents = []
    token_count = 0

    for content in contents:
        content_tokens = len(content.split())
        if token_count + content_tokens <= max_tokens:
            truncated_contents.append(content)
            token_count += content_tokens
        else:
            remaining_tokens = max_tokens - token_count
            truncated_content = " ".join(content.split()[:remaining_tokens])
            truncated_contents.append(truncated_content)
            break

    return "\n".join(truncated_contents)


def prune_datasets(alphas):
    new_alphas = []
    for alpha in alphas:
        dts = []
        for data in alpha["datasets"]:
            if data["field"] in alpha["code"]:
                dts.append(data)
        alp = alpha
        alp["datasets"] = dts
        new_alphas.append(alp)  # <= thêm dòng này
    return new_alphas


def split_alphas_neut(alphas):
    """Classify alphas into neutralization categories using flexible model fallback."""
    appended_alphas = []
    for i, alpha in enumerate(alphas):
        prompt = generate_neutralization_prompt(alpha)
        try:
            response_content, used_model = chat_with_fallback(
                messages=[{"role": "user", "content": prompt}], 
                max_tokens=512
            )
            logger.info(f"Using model {used_model} for split_alphas_neut (alpha {i+1}/{len(alphas)})")
            
            try:
                parsed = parse_json_from_text_or_raise(response_content)
                if isinstance(parsed, dict) and "category" in parsed:
                    cat = parsed["category"]
                    if cat in map:
                        logger.info(f"Alpha {i+1} classified as '{cat}'")
                    else:
                        logger.warning(f"Alpha {i+1} classified as unknown category '{cat}', using default")
                        cat = None
                else:
                    logger.warning(f"Alpha {i+1}: Invalid response format, using default category")
                    cat = None
            except Exception as e:
                logger.warning("split_alphas_neut: parsing failed: %s", e)
                cat = None
                
            alphak = alpha.copy()
            alphak["neutralizations"] = map.get(cat, ["market", "sector"])  # Default fallback
            appended_alphas.append(alphak)
            
        except Exception as e:
            logger.error(f"Fallback failed for alpha {i+1}: {e}")
            alphak = alpha.copy()
            alphak["neutralizations"] = map.get("price-volume", ["market", "sector"])  # Default fallback
            appended_alphas.append(alphak)
            
    return appended_alphas

def generate_region_analysis_prompt(alpha):
    """Generate prompt for analyzing alpha strategy to determine market region."""
    # Extract alpha description from various possible fields
    alpha_description = (
        alpha.get("description") or 
        alpha.get("trading_strategy") or 
        alpha.get("code") or 
        json.dumps(alpha, ensure_ascii=False)
    )
    
    # Truncate if too long
    if len(alpha_description.split()) > 5000:
        alpha_description = ' '.join(alpha_description.split()[:5000]) + ' [truncated]'
    
    # Extract region from alpha if already provided
    region_if_provided = alpha.get("region", "")
    if region_if_provided and region_if_provided != "UNK":
        region_context = region_if_provided
    else:
        region_context = ""
    
    prompt = f"""You are a financial AI assistant tasked with determining the most likely trading region for a given investment strategy.

[STRATEGY DESCRIPTION]
{alpha_description}
[STRATEGY DESCRIPTION]

[CONFIGURATION SETTINGS]
Language: Fast Expression
Instrument Type: Equity
Region: {region_context}
Universe: TOP3000
Delay: 1
Neutralization: Subindustry
Decay: 0
Truncation: 0.08
Pasteurization: On
Unit Handling: Verify
NaN Handling: Off
Test Period: 1 year, 0 months
[CONFIGURATION SETTINGS]

Instructions:
1. Carefully analyze both the strategy description and the configuration settings.
   - Look for explicit or implicit clues such as:
     • Stock exchange names (e.g., NYSE, NASDAQ, Shanghai Stock Exchange)
     • Country or city names (e.g., United States, China, Japan)
     • Stock ticker formats (e.g., AAPL, 600000.SS, 7203.T)
     • Currency mentions (USD, CNY, JPY)
     • Regulatory or economic context unique to a country or region
2. Identify the **most probable trading region** as a three‑letter ISO Alpha‑3 country code (e.g., USA, CHN, JPN, HKG, VNM).
3. If the information is inconclusive or too ambiguous, return `"UNK"` to indicate Unknown.
4. Output the result **only** as a JSON object in the following format:
{{"region": "<REGION_CODE>"}}
5. Do not include any explanation, reasoning steps, or extra text — only the JSON object."""
    
    return prompt.strip()

def split_alphas_region(alphas):
    """Analyze alpha strategies to determine their target market regions using flexible model fallback."""
    appended_alphas = []
    for i, alpha in enumerate(alphas):
        prompt = generate_region_analysis_prompt(alpha)
        try:
            response_content, used_model = chat_with_fallback(
                messages=[{"role": "user", "content": prompt}], 
                max_tokens=128  # Small response expected: just JSON
            )
            logger.info(f"Using model {used_model} for region analysis (alpha {i+1}/{len(alphas)})")
            
            try:
                parsed = parse_json_from_text_or_raise(response_content)
                if isinstance(parsed, dict) and "region" in parsed:
                    region = parsed["region"]
                    # Validate region code format (3 uppercase letters or UNK)
                    if region == "UNK" or (len(region) == 3 and region.isupper() and region.isalpha()):
                        detected_region = region
                    else:
                        logger.warning(f"Alpha {i+1}: Invalid region code format: {region}, defaulting to UNK")
                        detected_region = "UNK"
                else:
                    logger.warning(f"Alpha {i+1}: Region analysis - no 'region' field in response")
                    detected_region = "UNK"
            except Exception as e:
                logger.warning(f"Alpha {i+1}: Region analysis JSON parsing failed: {e}")
                detected_region = "UNK"
                
        except Exception as e:
            logger.error(f"Alpha {i+1}: Region analysis failed: {e}")
            detected_region = "UNK"
        
        alphak = alpha.copy()
        alphak["region"] = detected_region
        logger.info(f"Alpha {i+1} assigned to region: {detected_region}")
        appended_alphas.append(alphak)
        
    return appended_alphas



