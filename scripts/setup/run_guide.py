#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
from pathlib import Path
import argparse
import time

# Đường dẫn tới thư mục gốc của dự án
PROJECT_ROOT = Path(__file__).parent.absolute()
# Đường dẫn tới thư mục AlphaGenerator
ALPHA_GENERATOR_DIR = os.path.join(PROJECT_ROOT, 'AlphaGenerator')

# Danh sách các script có thể chạy
AVAILABLE_SCRIPTS = {
    'watchdog': {
        'file': 'watchdog.py',
        'description': 'Tự động hóa toàn bộ quy trình (git pull, xử lý PDF, xử lý chiến lược, gửi đến mô phỏng)',
        'requires_env': ['LLAMA_PARSE_API_KEYS', 'GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS']
    },
    'research': {
        'file': 'generate_from_research_pdfs.py',
        'description': 'Xử lý các file PDF nghiên cứu để tạo alpha',
        'requires_env': ['LLAMA_PARSE_API_KEYS', 'GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS']
    },
    'strategies': {
        'file': 'generate_from_strategies.py',
        'description': 'Xử lý các chiến lược giao dịch để tạo alpha',
        'requires_env': ['GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS']
    },
    'simulation': {
        'file': 'send_to_simulation.py',
        'description': 'Gửi các alpha đã xử lý đến mô-đun mô phỏng',
        'requires_env': []
    },
    'test': {
        'file': 'test_improvements.py',
        'description': 'Chạy kiểm tra các cải tiến (logging, retry, cache, parallel, config)',
        'requires_env': []
    },
    'example': {
        'file': 'examples/improved_processing.py',
        'description': 'Chạy ví dụ về cách sử dụng các cải tiến',
        'requires_env': []
    },
    'connection': {
        'file': 'test_connection.py',
        'description': 'Kiểm tra kết nối với các API (Groq, DeepInfra, OpenRouter)',
        'requires_env': ['GROQ_API_KEYS', 'DEEPINFRA_API_KEYS', 'OPENROUTER_API_KEYS']
    }
}


def check_environment():
    """Kiểm tra môi trường và các biến môi trường cần thiết"""
    # Kiểm tra Python version
    python_version = sys.version_info
    print(f"Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Kiểm tra các biến môi trường
    env_vars = {
        'LLAMA_PARSE_API_KEYS': os.environ.get('LLAMA_PARSE_API_KEYS'),
        'GROQ_API_KEYS': os.environ.get('GROQ_API_KEYS'),
        'DEEPINFRA_API_KEYS': os.environ.get('DEEPINFRA_API_KEYS')
    }
    
    print("\nKiểm tra biến môi trường:")
    for var, value in env_vars.items():
        status = "✓" if value else "✗"
        print(f"  {status} {var}")
    
    # Kiểm tra các thư viện cần thiết
    try:
        with open(os.path.join(PROJECT_ROOT, 'requirements.txt'), 'r', encoding='utf-8') as f:
            requirements = f.read().splitlines()
        
        print("\nKiểm tra các thư viện cần thiết:")
        missing_packages = []
        for req in requirements:
            if req and not req.startswith('#'):
                package = req.split('==')[0] if '==' in req else req
                try:
                    __import__(package.lower())
                    print(f"  ✓ {package}")
                except ImportError:
                    print(f"  ✗ {package}")
                    missing_packages.append(package)
        
        if missing_packages:
            print(f"\nCác thư viện còn thiếu: {', '.join(missing_packages)}")
            print("Cài đặt bằng lệnh: pip install -r requirements.txt")
    except Exception as e:
        print(f"Lỗi khi kiểm tra thư viện: {e}")


def run_script(script_name, args=None):
    """Chạy một script Python"""
    if script_name not in AVAILABLE_SCRIPTS:
        print(f"Lỗi: Script '{script_name}' không tồn tại.")
        return False
    
    script_info = AVAILABLE_SCRIPTS[script_name]
    script_path = os.path.join(ALPHA_GENERATOR_DIR, script_info['file'])
    
    # Kiểm tra các biến môi trường cần thiết
    missing_env = []
    for env_var in script_info['requires_env']:
        if not os.environ.get(env_var):
            missing_env.append(env_var)
    
    if missing_env:
        print(f"Lỗi: Thiếu các biến môi trường sau: {', '.join(missing_env)}")
        print("Vui lòng thiết lập các biến môi trường này trước khi chạy script.")
        return False
    
    # Chạy script
    try:
        # Thiết lập biến môi trường cho mã hóa UTF-8
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUTF8"] = "1"
        # Bỏ qua backend cục bộ của Transformers (chúng ta dùng API từ xa)
        env["TRANSFORMERS_NO_TORCH"] = "1"
        env["TRANSFORMERS_NO_TF"] = "1"
        env["TRANSFORMERS_NO_FLAX"] = "1"
        # Giảm nhiễu log/parallelism
        env["TOKENIZERS_PARALLELISM"] = "false"
        env["HF_HUB_DISABLE_TELEMETRY"] = "1"
        
        cmd = [sys.executable, script_path]
        if args:
            cmd.extend(args)
        
        print(f"\nĐang chạy {script_info['file']}...")
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding='utf-8',
            errors='replace',
            env=env
        )
        
        # Hiển thị output theo thời gian thực
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                print(output.strip())
        
        # Kiểm tra lỗi
        rc = process.poll()
        if rc != 0:
            error = process.stderr.read()
            print(f"Lỗi (exit code {rc}): {error}")
            return False
        
        print(f"\nScript {script_info['file']} đã chạy thành công!")
        return True
    except Exception as e:
        print(f"Lỗi khi chạy script: {e}")
        return False


def show_help():
    """Hiển thị thông tin trợ giúp"""
    print("\nHướng dẫn sử dụng AlphaGenerator:")
    print("\nCác script có thể chạy:")
    
    for name, info in AVAILABLE_SCRIPTS.items():
        print(f"  {name}: {info['description']}")
        if info['requires_env']:
            print(f"    - Yêu cầu biến môi trường: {', '.join(info['requires_env'])}")
    
    print("\nCách sử dụng:")
    print("  python run_guide.py [script_name] [args...]")
    print("  python run_guide.py check - Kiểm tra môi trường")
    print("  python run_guide.py help - Hiển thị trợ giúp này")
    
    print("\nQuy trình đầy đủ:")
    print("  1. Thiết lập biến môi trường (LLAMA_PARSE_API_KEYS, GROQ_API_KEYS, DEEPINFRA_API_KEYS, OPENROUTER_API_KEYS)")
    print("  2. Chạy 'python run_guide.py check' để kiểm tra môi trường")
    print("  3. Chạy 'python run_guide.py watchdog' để tự động hóa toàn bộ quy trình")
    print("  - Hoặc chạy từng bước riêng biệt:")
    print("    a. python run_guide.py research - Xử lý PDF nghiên cứu")
    print("    b. python run_guide.py strategies - Xử lý chiến lược giao dịch")
    print("    c. python run_guide.py simulation - Gửi đến mô phỏng")


def main():
    parser = argparse.ArgumentParser(description='Hướng dẫn chạy AlphaGenerator')
    parser.add_argument('command', nargs='?', default='help',
                        help='Lệnh để chạy (script_name, check, hoặc help)')
    parser.add_argument('args', nargs=argparse.REMAINDER,
                        help='Các tham số bổ sung cho script')
    
    args = parser.parse_args()
    
    if args.command == 'help':
        show_help()
    elif args.command == 'check':
        check_environment()
    elif args.command in AVAILABLE_SCRIPTS:
        run_script(args.command, args.args)
    else:
        print(f"Lỗi: Không nhận ra lệnh '{args.command}'")
        show_help()


if __name__ == '__main__':
    main()