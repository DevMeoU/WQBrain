import os
import json
from llama_parse import LlamaParse
from dotenv import load_dotenv
from .logger import get_logger
from .llm_api_client import chat_with_fallback
from .api_response_parser import parse_json_from_text_or_raise

logger = get_logger(__name__)

# Load environment variables
load_dotenv()

# Initialize LlamaParse API keys for PDF processing
LlamaParseAPIKeys = os.environ.get("LLAMA_PARSE_API_KEYS", "").split(",")
llama_parsers = [
    LlamaParse(api_key=k, result_type="markdown") for k in LlamaParseAPIKeys if k
]


def generate_distill_prompt(contents, max_tokens=50000):
    truncated_contents = truncate_contents(
        [content.text for content in contents], max_tokens - 1000
    )  # Reserve tokens for the prompt

    prompt = f"""
You are an AI assistant tasked with analyzing a financial research paper and providing ONLY a JSON object containing a list of any trading strategies mentioned in it that you have extracted. Respond **only** in valid JSON. Do not include explanations.

Your task is to thoroughly review the research paper provided in the following Markdown-formatted documents, delineated by [PAPER]:

[PAPER]
{truncated_contents}
[PAPER]

Please provide your analysis in a clear and structured manner, as ONLY and ONLY a JSON object (in the format {{ "strategies": [{{ "trading_strategy": "name_of_trading_strategy", "description": "your_trading_strategy" }}] }}, in the following way ONLY:
- If the research paper does not explicitly discuss any trading strategies, please simply return an empty JSON list in the object ({{"strategies": []}}) and nothing else.
- For each trading strategy identified, provide a detailed summary of the idea of the trading alpha and detailed implementation details that includes the following elements:
1. Specific trading strategies or approaches discussed in the paper. This included:
   - Long/short strategies
   - Factor-based strategies
   - Statistical arbitrage strategies
   - Momentum or mean-reversion strategies
   - Any other novel or unique trading strategies introduced in the paper
2. Important details about the implementation of the trading strategies, including:
   - Required data inputs or signals
   - Timeframes or holding periods
   - Portfolio construction or risk management techniques
   - Backtesting or simulation results
3. Any and all other relevant information that could be useful for translating the trading strategies into executable alpha expressions. If you can include mathematical formulas, do so.

Remember, the ultimate goal is to use the extracted strategies as inputs for generating alpha expressions. So, aim to provide a comprehensive and actionable summary that captures the essential elements of any trading strategies present in the paper.

Please write the JSON object ONLY below:
"""
    return prompt.strip()


def create_alphas_from_paper(content):
    """Extract trading strategies from research paper content using flexible model fallback."""
    prompt = generate_distill_prompt(content)
    try:
        response_content, used_model = chat_with_fallback(
            messages=[{"role": "user", "content": prompt}], 
            max_tokens=2048
        )
        logger.info(f"Using model {used_model} for create_alphas_from_paper")
        logger.debug("Full API response (truncated): %s", (response_content or "")[:2000].replace("\n","\\n"))

        try:
            parsed = parse_json_from_text_or_raise(response_content)
            strategies = parsed.get("strategies", []) if isinstance(parsed, dict) else []
            if not strategies:
                logger.warning("No strategies found in response")
            else:
                logger.info(f"Successfully extracted {len(strategies)} strategies from paper")
            return strategies
        except Exception as e:
            logger.error("JSON parsing/extraction failed for create_alphas_from_paper: %s", e)
            return []
    except Exception as e:
        logger.exception("Error in create_alphas_from_paper: %s", e)
        return []


def create_alphas_from_strategy(txtpath):
    with open(txtpath, "r", encoding='utf-8') as f:
        content = f.read()

    return {
        "trading_strategy": txtpath.split("/")[-1].split("\\")[-1],
        "description": content,
    }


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
