import os
import logging
import datetime
from logging.handlers import RotatingFileHandler

# Try to import colorlog, fallback to standard logging if not available
try:
    import colorlog
    COLORLOG_AVAILABLE = True
except ImportError:
    COLORLOG_AVAILABLE = False


def setup_logger(name, log_file=None, level=logging.INFO):
    """
    Thiết lập logger với định dạng cụ thể và xử lý file
    """
    # Tạo thư mục logs nếu chưa tồn tại
    if log_file:
        log_dir = os.path.dirname(log_file)
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
    
    # Tạo logger
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Định dạng log
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Thêm handler cho console với màu sắc
    console_handler = logging.StreamHandler()
    # Best-effort: set UTF-8 for console stream if supported
    try:
        stream = getattr(console_handler, "stream", None)
        if stream and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    except Exception:
        pass
    
    if COLORLOG_AVAILABLE:
        colored_formatter = colorlog.ColoredFormatter(
            '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s%(reset)s',
            datefmt='%Y-%m-%d %H:%M:%S',
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'bold_red',
            },
            secondary_log_colors={
                'message': {
                    'WARNING': 'bold_yellow',
                    'ERROR': 'bold_red',
                    'CRITICAL': 'bold_red'
                }
            },
            style='%'
        )
        console_handler.setFormatter(colored_formatter)
    else:
        # Fallback to standard formatter if colorlog is not available
        standard_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(standard_formatter)
    logger.addHandler(console_handler)
    
    # Thêm handler cho file nếu có
    if log_file:
        file_handler = RotatingFileHandler(
            log_file, maxBytes=10*1024*1024, backupCount=5, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(module_name):
    """
    Lấy logger cho module cụ thể
    
    Args:
        module_name (str): Tên của module
        
    Returns:
        logging.Logger: Logger đã được cấu hình
    """
    log_level = os.environ.get('LOG_LEVEL', 'INFO')
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Tạo tên file log dựa trên ngày và module
    today = datetime.datetime.now().strftime('%Y-%m-%d')
    log_file = os.path.join('logs', f'{today}_{module_name}.log')
    
    return setup_logger(module_name, log_file, level)


# Các hàm tiện ích để log các sự kiện quan trọng
def log_api_call(logger, provider, model, endpoint, success=True, error=None):
    """
    Log thông tin về API call
    
    Args:
        logger (logging.Logger): Logger để ghi log
        provider (str): Nhà cung cấp API (Groq, DeepInfra, ...)
        model (str): Tên mô hình được sử dụng
        endpoint (str): Endpoint API được gọi
        success (bool, optional): API call có thành công không. Mặc định là True
        error (Exception, optional): Lỗi nếu API call thất bại
    """
    if success:
        logger.info(f"API Call: {provider} - {model} - {endpoint} - Success")
    else:
        logger.error(f"API Call: {provider} - {model} - {endpoint} - Failed: {error}")


def log_processing_step(logger, step_name, file_path=None, success=True, error=None):
    """
    Log thông tin về bước xử lý
    
    Args:
        logger (logging.Logger): Logger để ghi log
        step_name (str): Tên của bước xử lý
        file_path (str, optional): Đường dẫn đến file đang được xử lý
        success (bool, optional): Bước xử lý có thành công không. Mặc định là True
        error (Exception, optional): Lỗi nếu bước xử lý thất bại
    """
    if file_path:
        if success:
            logger.info(f"Processing Step: {step_name} - File: {file_path} - Success")
        else:
            logger.error(f"Processing Step: {step_name} - File: {file_path} - Failed: {error}")
    else:
        if success:
            logger.info(f"Processing Step: {step_name} - Success")
        else:
            logger.error(f"Processing Step: {step_name} - Failed: {error}")