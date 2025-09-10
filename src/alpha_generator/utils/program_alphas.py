import os
import json
import random
import re
import tiktoken
from dotenv import load_dotenv
from .llm_api_client import chat_with_fallback
from .logger import get_logger
from .api_response_parser import parse_json_from_text_or_raise

logger = get_logger(__name__)

# Load environment variables
load_dotenv()

def count_tokens(text):
    """Đếm số token trong văn bản"""
    encoding = tiktoken.encoding_for_model("gpt-3.5-turbo")
    return len(encoding.encode(text))

def split_text(text, max_tokens=3000):
    """Chia văn bản thành các phần nhỏ"""
    encoding = tiktoken.encoding_for_model("gpt-3.5-turbo")
    tokens = encoding.encode(text)
    chunks = []
    
    for i in range(0, len(tokens), max_tokens):
        chunk_tokens = tokens[i:i + max_tokens]
        chunk_text = encoding.decode(chunk_tokens)
        chunks.append(chunk_text)
    
    return chunks

def generate_dataset_prompt(alpha, max_tokens=50000):
    # Fix the file path to use the new structure
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    dataset_path = os.path.join(project_root, "reference_documentation", "datasets_chn.md" if alpha["region"] == "CHN" else "datasets_usa.md")
    
    with open(dataset_path, "r", encoding='utf-8') as f:
        table = f.read()

    # Sửa hàm truncate_alphas để làm việc với single alpha
    truncated_alpha = truncate_alpha(alpha["description"], max_tokens - 1000)

    prompt = f"""
    You are an AI assistant tasked with analyzing a trading strategy and providing ONLY a JSON list of datasets from a predefined list that are relevant to the strategy. Your task is to thoroughly review the strategy provided below, delineated by [ALPHA]:

    [ALPHA]
    {truncated_alpha}
    [ALPHA]

    Here is the predefined list of datasets you can choose from:
    {table}

    Please provide your analysis in a clear and structured manner, as ONLY a JSON list (in the format [{{"field": "field", "description": "description", "dataset": "dataset"}}], in the following way ONLY:
    - Have a maximum of 10-15 most relevant datasets, and minimize redundant datasets.
    - The datasets should be directly related to the strategy's implementation or testing - look for financial keywords.
    - For each strategy, identify and list the datasets that are relevant based on the strategy's description.
    - Include datasets that could be used to implement or test the strategy, focusing on the data inputs or signals mentioned.
    - If a strategy does not require specific datasets or if the relevance is unclear, you may omit it from your response.

    Remember, the goal is to use the extracted datasets as inputs for generating alpha expressions. So, aim to provide a comprehensive and actionable summary that captures the essential datasets present in the strategy descriptions.

    Please write the JSON list ONLY below:
    """
    return prompt.strip()

def truncate_alpha(alpha_text, max_tokens):
    """Cắt bớt nội dung alpha để phù hợp với giới hạn token"""
    text = alpha_text if isinstance(alpha_text, str) else json.dumps(alpha_text, ensure_ascii=False)
    encoding = tiktoken.encoding_for_model("gpt-3.5-turbo")
    tokens = encoding.encode(text)
    
    if len(tokens) <= max_tokens:
        return text
        
    truncated_tokens = tokens[:max_tokens]
    return encoding.decode(truncated_tokens)

def find_datasets_from_alphas(alphas):
    """Find relevant datasets for each alpha using flexible model fallback."""
    appended_alphas = []
    for i, alpha in enumerate(alphas):
        try:
            prompt = generate_dataset_prompt(alpha)
            response_content, used_model = chat_with_fallback(
                messages=[{"role": "user", "content": prompt}], 
                max_tokens=1536
            )
            logger.info(f"Using model {used_model} for find_datasets_from_alphas (alpha {i+1}/{len(alphas)})")
            
            try:
                parsed = parse_json_from_text_or_raise(response_content)
                datasets = []
                if isinstance(parsed, list):
                    datasets = parsed
                elif isinstance(parsed, dict) and "datasets" in parsed:
                    datasets = parsed["datasets"]
                
                logger.info(f"Found {len(datasets)} datasets for alpha {i+1}")
            except Exception as e:
                logger.error("Failed to parse datasets JSON: %s", e)
                datasets = []
                
            alpha_with_ds = dict(alpha)
            alpha_with_ds["datasets"] = datasets
            appended_alphas.append(alpha_with_ds)
            
        except Exception as e:
            logger.error(f"Fallback failed for alpha {alpha.get('name', 'unknown')} (alpha {i+1}): {e}")
            # Add alpha without datasets on failure
            alpha_with_ds = dict(alpha)
            alpha_with_ds["datasets"] = []
            appended_alphas.append(alpha_with_ds)
            
    return appended_alphas

def escape_braces(text):
    """Thoát ngoặc nhọn trong văn bản để tránh lỗi f-string"""
    return text.replace('{', '{{').replace('}', '}}')

def generate_code_prompt(alpha, max_tokens=50000):
    # Fix the file paths to use the new structure
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    syntax_path = os.path.join(project_root, "reference_documentation", "syntax.md")
    dataset_path = os.path.join(project_root, "reference_documentation", "datasets_chn.md" if alpha["region"] == "CHN" else "datasets_usa.md")
    
    with open(syntax_path, "r", encoding='utf-8') as f:
        syntax = f.read()
        
    with open(dataset_path, "r", encoding='utf-8') as f:
        table = f.read()

    # Chuẩn bị nội dung alpha đầy đủ với thoát ngoặc
    alpha_content = f"""
    Name: {escape_braces(alpha.get('name', 'N/A'))}
    Region: {escape_braces(alpha.get('region', 'N/A'))}
    Description: {escape_braces(alpha.get('description', 'N/A'))}
    Datasets: {escape_braces(str(alpha.get('datasets', [])))}
    """

    prompt = f"""
    You are an AI assistant tasked with analyzing a trading strategy and providing ONLY a JSON object with the code to the alpha in WorldQuant Fast Expression Language. Your task is to thoroughly review the strategies provided below, delineated by [ALPHA]:

    [ALPHA]
    {alpha_content}
    [ALPHA]

    IMPORTANT: Here are the exhaustive list of datasets you are allowed to use, along with coverage (higher is better) and the number of people using it in their alphas:
    {table}

    Here is an overview of the operators of the language you have to use:
    {syntax}

    Please provide your code, as ONLY a JSON object (in the format {{"code": "<your code>"}}, in the following way ONLY:
    - Use the relevant datasets I have given you as part of the alpha. However, only use the datasets you need. Remember, keep the alpha simple and use only the operators and dataset you need.
    - VERY IMPORTANT: ONLY use the given datasets as variables. No other variables are allowed.
    - In simple terms, BRAIN platform uses an Alpha to create a vector of weights, with each weight corresponding to one of the stocks in the selected universe. This creates a portfolio for each day in the simulation period, which can then be used to calculate that day's Profit and Loss (PnL).

    Please write the JSON with the code ONLY below:
    """
    return prompt.strip()

def safely_parse_json_response(text: str):
    # Cố gắng lấy phần JSON “sạch” trong response có thể kèm text/markdown
    try:
        # Thử parse trực tiếp
        return json.loads(text)
    except Exception:
        pass
    try:
        # Tìm khối code JSON trong ```json ... ``` hoặc ``` ... ```
        fence = re.search(r"```(?:json)?\s*(\{.*?\}|\[.*?\])\s*```", text, flags=re.S)
        if fence:
            return json.loads(fence.group(1))
    except Exception:
        pass
    try:
        # Lấy substring từ { đầu tiên đến } cuối cùng hoặc [ ... ]
        brace = text.find("{")
        rbrace = text.rfind("}")
        bracket = text.find("[")
        rbracket = text.rfind("]")
        candidates = []
        if brace != -1 and rbrace != -1 and rbrace > brace:
            candidates.append(text[brace : rbrace + 1])
        if bracket != -1 and rbracket != -1 and rbracket > bracket:
            candidates.append(text[bracket : rbracket + 1])
        for c in candidates:
            try:
                return json.loads(c)
            except Exception:
                continue
    except Exception:
        pass
    return None

def create_code_from_alphas(alphas):
    """Generate WorldQuant Fast Expression code for each alpha using flexible model fallback."""
    appended_alphas = []
    for i, alpha in enumerate(alphas):
        try:
            prompt = generate_code_prompt(alpha)
            response_content, used_model = chat_with_fallback(
                messages=[{"role": "user", "content": prompt}], 
                max_tokens=2048
            )
            logger.info(f"Using model {used_model} for create_code_from_alphas (alpha {i+1}/{len(alphas)})")
            
            try:
                parsed = parse_json_from_text_or_raise(response_content)
                code_value = ""
                if isinstance(parsed, dict):
                    code_value = parsed.get("code", "")
                elif isinstance(parsed, list) and parsed and isinstance(parsed[0], dict):
                    code_value = parsed[0].get("code", "")
                
                if code_value:
                    logger.info(f"Generated code for alpha {i+1}: {code_value[:50]}...")
                else:
                    logger.warning(f"No code generated for alpha {i+1}")
                    
            except Exception as e:
                logger.error("Failed to parse code JSON: %s", e)
                code_value = ""
                
            alpha_with_code = dict(alpha)
            alpha_with_code["code"] = (code_value or "").strip()
            appended_alphas.append(alpha_with_code)
            
        except Exception as e:
            logger.error(f"Fallback failed for alpha {alpha.get('name', 'unknown')} (alpha {i+1}): {e}")
            # Add alpha without code on failure
            alpha_with_code = dict(alpha)
            alpha_with_code["code"] = ""
            appended_alphas.append(alpha_with_code)
            
    return appended_alphas

