import time
import random
import functools
from typing import Callable, List, Any, Optional, Type, Union

from .logger import get_logger

logger = get_logger('retry')


class RetryException(Exception):
    """Exception được ném ra khi tất cả các lần retry đều thất bại"""
    pass


def retry_with_exponential_backoff(
    max_retries: int = 5,
    initial_delay: float = 1.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    max_delay: float = 60.0,
    exceptions_to_retry: List[Type[Exception]] = None
) -> Callable:
    """
    Decorator để retry một hàm với exponential backoff
    
    Args:
        max_retries (int): Số lần retry tối đa
        initial_delay (float): Thời gian delay ban đầu (giây)
        exponential_base (float): Cơ số mũ cho backoff
        jitter (bool): Có thêm jitter ngẫu nhiên không
        max_delay (float): Thời gian delay tối đa (giây)
        exceptions_to_retry (List[Type[Exception]]): Danh sách các loại exception cần retry
        
    Returns:
        Callable: Decorator function
    """
    if exceptions_to_retry is None:
        exceptions_to_retry = [Exception]
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            delay = initial_delay
            
            for retry_count in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except tuple(exceptions_to_retry) as e:
                    if retry_count == max_retries:
                        logger.error(f"All {max_retries} retries failed for {func.__name__}")
                        raise RetryException(f"All {max_retries} retries failed") from e
                    
                    # Tính toán delay cho lần retry tiếp theo
                    delay = min(delay * exponential_base, max_delay)
                    
                    # Thêm jitter nếu được yêu cầu
                    if jitter:
                        delay = delay * (0.5 + random.random())
                    
                    logger.warning(
                        f"Retry {retry_count + 1}/{max_retries} for {func.__name__} "
                        f"after {delay:.2f}s due to: {str(e)}"
                    )
                    
                    time.sleep(delay)
        
        return wrapper
    
    return decorator


def retry_with_different_providers(
    providers: List[str],
    get_provider_func: Callable[[str], Any],
    max_retries_per_provider: int = 3,
    exceptions_to_retry: List[Type[Exception]] = None
) -> Callable:
    """
    Decorator để retry một hàm với các nhà cung cấp khác nhau
    
    Args:
        providers (List[str]): Danh sách các nhà cung cấp theo thứ tự ưu tiên
        get_provider_func (Callable): Hàm để lấy client/model từ tên nhà cung cấp
        max_retries_per_provider (int): Số lần retry tối đa cho mỗi nhà cung cấp
        exceptions_to_retry (List[Type[Exception]]): Danh sách các loại exception cần retry
        
    Returns:
        Callable: Decorator function
    """
    if exceptions_to_retry is None:
        exceptions_to_retry = [Exception]
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            
            for provider in providers:
                provider_client = get_provider_func(provider)
                if provider_client is None:
                    logger.warning(f"Provider {provider} not available, skipping")
                    continue
                
                # Thử với nhà cung cấp hiện tại
                for retry_count in range(max_retries_per_provider):
                    try:
                        return func(provider_client, *args, **kwargs)
                    except tuple(exceptions_to_retry) as e:
                        last_exception = e
                        if retry_count < max_retries_per_provider - 1:
                            logger.warning(
                                f"Retry {retry_count + 1}/{max_retries_per_provider} "
                                f"for {func.__name__} with provider {provider} due to: {str(e)}"
                            )
                            time.sleep(1 * (retry_count + 1))  # Simple backoff
                        else:
                            logger.error(
                                f"All {max_retries_per_provider} retries failed for "
                                f"{func.__name__} with provider {provider}"
                            )
            
            # Nếu tất cả các nhà cung cấp đều thất bại
            if last_exception:
                raise RetryException(
                    f"All providers ({', '.join(providers)}) failed for {func.__name__}"
                ) from last_exception
            else:
                raise RetryException(f"No providers available for {func.__name__}")
        
        return wrapper
    
    return decorator