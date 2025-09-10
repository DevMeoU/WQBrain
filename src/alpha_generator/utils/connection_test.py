import os
import openai
import sys
import io
import codecs
from pathlib import Path
from dotenv import load_dotenv

# Add the src directory to Python path for imports
project_root = Path(__file__).parent.parent.parent.parent
src_dir = project_root / "src"
sys.path.insert(0, str(src_dir))

from src.alpha_generator.utils.llm_api_client import get_available_free_models

# Đặt encoding cho stdout thành UTF-8 để hỗ trợ hiển thị tiếng Việt
if sys.stdout.encoding != 'utf-8':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    else:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

try:
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer)
except AttributeError:
    pass

# Load environment variables
load_dotenv()

# Initialize API keys
GroqAPIKeys = os.environ.get("GROQ_API_KEYS", "").split(",")
DeepInfraAPIKeys = os.environ.get("DEEPINFRA_API_KEYS", "").split(",")
OPENROUTER_API_KEYS = os.environ.get("OPENROUTER_API_KEYS", "").split(",")

# Model configurations
GROQ_MODELS = {
    "primary": "openai/gpt-oss-120b",
    "fallback": ["llama3-70b-8192", "llama3-8b-8192", "gemma-7b-it"]
}

DEEPINFRA_MODELS = {
    "primary": "mistralai/Mixtral-8x22B-Instruct-v0.1",
    "fallback": ["meta-llama/Meta-Llama-3-70B", "microsoft/WizardLM-2-8x22B"]
}

# Create separate clients for each provider
groq_clients = [
    openai.OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=k,
    )
    for k in GroqAPIKeys if k
]

deepinfra_clients = [
    openai.OpenAI(
        base_url="https://api.deepinfra.com/v1/openai",
        api_key=k,
    )
    for k in DeepInfraAPIKeys if k
]

def test_groq_connection():
    """Test connection to Groq API"""
    if not groq_clients:
        print("Không có Groq API key được cấu hình")
        return False
    
    try:
        client = groq_clients[0]
        response = client.chat.completions.create(
            model=GROQ_MODELS["primary"],
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Hello, can you hear me?"}
            ],
            max_tokens=100
        )
        print(f"Kết nối Groq thành công với mô hình {GROQ_MODELS['primary']}")
        print(f"Phản hồi: {response.choices[0].message.content}")
        return True
    except Exception as e:
        print(f"Lỗi kết nối Groq: {e}")
        return False

def test_deepinfra_connection():
    """Test connection to DeepInfra API"""
    if not deepinfra_clients:
        print("Không có DeepInfra API key được cấu hình")
        return False
    
    try:
        client = deepinfra_clients[0]
        response = client.chat.completions.create(
            model=DEEPINFRA_MODELS["primary"],
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Hello, can you hear me?"}
            ],
            max_tokens=100
        )
        print(f"Kết nối DeepInfra thành công với mô hình {DEEPINFRA_MODELS['primary']}")
        print(f"Phản hồi: {response.choices[0].message.content}")
        return True
    except Exception as e:
        print(f"Lỗi kết nối DeepInfra: {e}")
        return False

def test_openrouter_connection():
    if not OPENROUTER_API_KEYS:
        print("Không có OpenRouter API key được cấu hình")
        return False
    
    try:
        client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=OPENROUTER_API_KEYS[0]
        )
        models = ["openrouter/auto"] + (get_available_free_models() or [])
        last_err = None
        for m in models:
            try:
                response = client.chat.completions.create(
                    model=m,
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant."},
                        {"role": "user", "content": "Hello, can you hear me?"}
                    ],
                    max_tokens=32
                )
                print(f"Kết nối OpenRouter thành công (model: {m})")
                print(f"Phản hồi: {response.choices[0].message.content}")
                return True
            except Exception as e:
                last_err = e
                continue
        print(f"Lỗi kết nối OpenRouter: {last_err}")
        return False
    except Exception as e:
        print(f"Lỗi kết nối OpenRouter: {e}")
        return False

def main():
    print("Kiểm tra kết nối với các API LLM...")
    print("\n=== Kiểm tra Groq ===")
    groq_success = test_groq_connection()
    
    print("\n=== Kiểm tra DeepInfra ===")
    deepinfra_success = test_deepinfra_connection()
    
    print("\n=== Kiểm tra OpenRouter ===")
    openrouter_success = test_openrouter_connection()
    
    print("\n=== Kết quả kiểm tra ===")
    if groq_success:
        print("✅ Groq: Kết nối thành công")
    else:
        print("❌ Groq: Kết nối thất bại")
        
    if deepinfra_success:
        print("✅ DeepInfra: Kết nối thành công")
    else:
        print("❌ DeepInfra: Kết nối thất bại")
    
    if openrouter_success:
        print("✅ OpenRouter: Kết nối thành công")
    else:
        print("❌ OpenRouter: Kết nối thất bại")

if __name__ == "__main__":
    main()