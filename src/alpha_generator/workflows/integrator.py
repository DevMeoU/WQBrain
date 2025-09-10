import os
import sys
import importlib
import inspect
from typing import List, Dict, Any, Optional

# Thêm các module cần tích hợp
from src.alpha_generator.utils.logger import get_logger
from src.alpha_generator.utils.retry import retry_with_exponential_backoff, retry_with_different_providers
from src.alpha_generator.utils.cache import FileCache, cached
from src.alpha_generator.utils.parallel import get_processor
from src.alpha_generator.utils.config import get_config

# Khởi tạo logger
logger = get_logger('integrator')
config = get_config()


def integrate_logging(module_path: str) -> None:
    """Tích hợp logging vào module"""
    logger.info(f"Integrating logging into {module_path}")
    
    try:
        # Import module
        module_name = module_path.replace('/', '.').replace('\\', '.')
        if module_name.endswith('.py'):
            module_name = module_name[:-3]
        
        module = importlib.import_module(module_name)
        
        # Kiểm tra xem module đã có logger chưa
        if hasattr(module, 'logger'):
            logger.info(f"Module {module_name} already has logger")
            return
        
        # Tạo file mới với logger
        with open(module_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Thêm import logger
        import_statement = "from src.alpha_generator.utils.logger import get_logger\n\nlogger = get_logger('{}')\n"
        module_short_name = module_name.split('.')[-1]
        import_statement = import_statement.format(module_short_name)
        
        # Thay thế print statements bằng logger
        lines = content.splitlines()
        new_lines = []
        for line in lines:
            if 'import ' in line and 'logger' not in line and len(new_lines) < 10:
                new_lines.append(line)
                if 'import ' in line and 'from ' not in line:
                    new_lines.append(import_statement)
            elif 'from ' in line and 'import ' in line and 'logger' not in line and len(new_lines) < 10:
                new_lines.append(line)
                if 'from ' in line and 'import ' in line:
                    new_lines.append(import_statement)
            else:
                # Thay thế print bằng logger
                if 'print(' in line:
                    indent = line[:len(line) - len(line.lstrip())]
                    message = line.strip()[6:-1]  # Loại bỏ print( và )
                    if '"' in message or "'" in message:
                        new_line = f"{indent}logger.info({message})"
                    else:
                        new_line = f"{indent}logger.info('{message}')"
                    new_lines.append(new_line)
                else:
                    new_lines.append(line)
        
        new_content = '\n'.join(new_lines)
        
        # Ghi nội dung mới vào file
        with open(module_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        logger.info(f"Successfully integrated logging into {module_path}")
    
    except Exception as e:
        logger.error(f"Error integrating logging into {module_path}: {e}")


def integrate_retry(module_path: str) -> None:
    """Tích hợp retry vào module"""
    logger.info(f"Integrating retry into {module_path}")
    
    try:
        # Import module
        module_name = module_path.replace('/', '.').replace('\\', '.')
        if module_name.endswith('.py'):
            module_name = module_name[:-3]
        
        module = importlib.import_module(module_name)
        
        # Tìm các hàm gọi API
        api_functions = []
        for name, obj in inspect.getmembers(module):
            if inspect.isfunction(obj) and ('api' in name.lower() or 'call' in name.lower() or 'request' in name.lower()):
                api_functions.append(name)
        
        if not api_functions:
            logger.info(f"No API functions found in {module_name}")
            return
        
        # Đọc nội dung file
        with open(module_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Thêm import retry
        import_statement = "from src.alpha_generator.utils.retry import retry_with_exponential_backoff, retry_with_different_providers\n"
        if import_statement not in content:
            lines = content.splitlines()
            new_lines = []
            import_added = False
            
            for line in lines:
                new_lines.append(line)
                if 'import ' in line and not import_added and len(new_lines) < 15:
                    new_lines.append(import_statement)
                    import_added = True
            
            if not import_added:
                new_lines.insert(0, import_statement)
            
            # Thêm decorator cho các hàm API
            content = '\n'.join(new_lines)
            for func_name in api_functions:
                # Tìm định nghĩa hàm
                func_pattern = f"def {func_name}("
                if func_pattern in content and f"@retry_with_exponential_backoff" not in content.split(func_pattern)[0].split('\n')[-1]:
                    # Thêm decorator
                    decorator = """@retry_with_exponential_backoff(
    max_retries=config.get('api.groq.max_retries', 3),
    initial_delay=config.get('api.groq.initial_delay', 1),
    backoff_factor=config.get('api.groq.backoff_factor', 2)
)"""
                    content = content.replace(func_pattern, f"{decorator}\ndef {func_name}(")
            
            # Ghi nội dung mới vào file
            with open(module_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Successfully integrated retry into {module_path} for functions: {api_functions}")
    
    except Exception as e:
        logger.error(f"Error integrating retry into {module_path}: {e}")


def integrate_cache(module_path: str) -> None:
    """Tích hợp cache vào module"""
    logger.info(f"Integrating cache into {module_path}")
    
    try:
        # Import module
        module_name = module_path.replace('/', '.').replace('\\', '.')
        if module_name.endswith('.py'):
            module_name = module_name[:-3]
        
        module = importlib.import_module(module_name)
        
        # Tìm các hàm xử lý file
        file_functions = []
        for name, obj in inspect.getmembers(module):
            if inspect.isfunction(obj) and ('file' in name.lower() or 'process' in name.lower() or 'parse' in name.lower()):
                # Kiểm tra xem hàm có tham số file_path không
                sig = inspect.signature(obj)
                if 'file_path' in sig.parameters or 'filepath' in sig.parameters or 'path' in sig.parameters:
                    file_functions.append(name)
        
        if not file_functions:
            logger.info(f"No file processing functions found in {module_name}")
            return
        
        # Đọc nội dung file
        with open(module_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Thêm import cache
        import_statement = "from src.alpha_generator.utils.cache import FileCache, cached\n\ncache = FileCache(cache_dir='.cache')\n"
        if "from utils.cache import" not in content:
            lines = content.splitlines()
            new_lines = []
            import_added = False
            
            for line in lines:
                new_lines.append(line)
                if 'import ' in line and not import_added and len(new_lines) < 15:
                    new_lines.append(import_statement)
                    import_added = True
            
            if not import_added:
                new_lines.insert(0, import_statement)
            
            # Thêm decorator cho các hàm xử lý file
            content = '\n'.join(new_lines)
            for func_name in file_functions:
                # Tìm định nghĩa hàm
                func_pattern = f"def {func_name}("
                if func_pattern in content and f"@cached" not in content.split(func_pattern)[0].split('\n')[-1]:
                    # Thêm decorator
                    decorator = "@cached(cache)"
                    content = content.replace(func_pattern, f"{decorator}\ndef {func_name}(")
            
            # Ghi nội dung mới vào file
            with open(module_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Successfully integrated cache into {module_path} for functions: {file_functions}")
    
    except Exception as e:
        logger.error(f"Error integrating cache into {module_path}: {e}")


def integrate_parallel(module_path: str) -> None:
    """Tích hợp xử lý song song vào module"""
    logger.info(f"Integrating parallel processing into {module_path}")
    
    try:
        # Import module
        module_name = module_path.replace('/', '.').replace('\\', '.')
        if module_name.endswith('.py'):
            module_name = module_name[:-3]
        
        module = importlib.import_module(module_name)
        
        # Tìm các hàm xử lý nhiều file
        batch_functions = []
        for name, obj in inspect.getmembers(module):
            if inspect.isfunction(obj):
                # Kiểm tra xem hàm có vòng lặp for không
                source = inspect.getsource(obj)
                if 'for ' in source and ('file' in source.lower() or 'process' in source.lower()):
                    batch_functions.append(name)
        
        if not batch_functions:
            logger.info(f"No batch processing functions found in {module_name}")
            return
        
        # Đọc nội dung file
        with open(module_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Thêm import parallel
        import_statement = "from src.alpha_generator.utils.parallel import get_processor\n\nprocessor = get_processor()\n"
        if "from utils.parallel import" not in content:
            lines = content.splitlines()
            new_lines = []
            import_added = False
            
            for line in lines:
                new_lines.append(line)
                if 'import ' in line and not import_added and len(new_lines) < 15:
                    new_lines.append(import_statement)
                    import_added = True
            
            if not import_added:
                new_lines.insert(0, import_statement)
            
            content = '\n'.join(new_lines)
            
            # Ghi nội dung mới vào file
            with open(module_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Successfully integrated parallel processing into {module_path}")
            logger.info(f"Manual integration required for functions: {batch_functions}")
            logger.info(f"Replace for loops with processor.process_map() or processor.process_batch()")
    
    except Exception as e:
        logger.error(f"Error integrating parallel processing into {module_path}: {e}")


def integrate_config(module_path: str) -> None:
    """Tích hợp config vào module"""
    logger.info(f"Integrating config into {module_path}")
    
    try:
        # Đọc nội dung file
        with open(module_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Tìm các hằng số
        lines = content.splitlines()
        constants = []
        for line in lines:
            line = line.strip()
            if line and '=' in line and not line.startswith('#') and not 'def ' in line and not 'class ' in line:
                parts = line.split('=')
                name = parts[0].strip()
                if name.isupper() and ' ' not in name:
                    constants.append(name)
        
        if not constants:
            logger.info(f"No constants found in {module_path}")
            return
        
        # Thêm import config
        import_statement = "from src.alpha_generator.utils.config import get_config\n\nconfig = get_config()\n"
        if "from utils.config import" not in content:
            new_lines = []
            import_added = False
            
            for line in lines:
                new_lines.append(line)
                if 'import ' in line and not import_added and len(new_lines) < 15:
                    new_lines.append(import_statement)
                    import_added = True
            
            if not import_added:
                new_lines.insert(0, import_statement)
            
            content = '\n'.join(new_lines)
            
            # Ghi nội dung mới vào file
            with open(module_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Successfully integrated config into {module_path}")
            logger.info(f"Manual integration required for constants: {constants}")
            logger.info(f"Replace constants with config.get() calls")
    
    except Exception as e:
        logger.error(f"Error integrating config into {module_path}: {e}")


def find_python_files(directory: str) -> List[str]:
    """Tìm tất cả các file Python trong thư mục"""
    python_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    return python_files


def main():
    logger.info("Starting integration of improvements")
    
    # Tìm tất cả các file Python trong thư mục AlphaGenerator
    directory = os.path.dirname(os.path.abspath(__file__))
    python_files = find_python_files(directory)
    
    logger.info(f"Found {len(python_files)} Python files")
    
    # Loại bỏ các file trong thư mục utils và examples
    python_files = [f for f in python_files if 'utils' not in f and 'examples' not in f and 'integrate_improvements.py' not in f]
    
    logger.info(f"Processing {len(python_files)} Python files")
    
    # Tích hợp các cải tiến vào từng file
    for file_path in python_files:
        logger.info(f"Processing {file_path}")
        
        # Tích hợp logging
        integrate_logging(file_path)
        
        # Tích hợp retry
        integrate_retry(file_path)
        
        # Tích hợp cache
        integrate_cache(file_path)
        
        # Tích hợp parallel
        integrate_parallel(file_path)
        
        # Tích hợp config
        integrate_config(file_path)
    
    logger.info("Integration completed")
    logger.info("Please review the changes and make any necessary manual adjustments")


if __name__ == "__main__":
    main()