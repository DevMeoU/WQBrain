import os
import time
import asyncio
import concurrent.futures
from typing import Any, Callable, Dict, List, Optional, Union, TypeVar, Generic
from functools import partial

from .logger import get_logger
from .config import get_config

logger = get_logger('parallel')
config = get_config()

T = TypeVar('T')
R = TypeVar('R')


class ParallelProcessor:
    """Lớp xử lý song song các tác vụ"""
    
    def __init__(self, max_workers: Optional[int] = None):
        """
        Khởi tạo ParallelProcessor
        
        Args:
            max_workers (int, optional): Số lượng worker tối đa. Nếu None, sẽ lấy từ cấu hình.
        """
        if max_workers is None:
            max_workers = config.get('processing.parallel.max_workers', 4)
        
        self.max_workers = max_workers
        logger.info(f"Initialized ParallelProcessor with {max_workers} workers")
    
    def process_map(self, func: Callable[[T], R], items: List[T], *args, **kwargs) -> List[R]:
        """
        Xử lý song song một danh sách các item
        
        Args:
            func (Callable): Hàm xử lý mỗi item
            items (List): Danh sách các item cần xử lý
            *args, **kwargs: Các tham số bổ sung cho func
        
        Returns:
            List: Danh sách kết quả
        """
        if not items:
            return []
        
        if not config.get('processing.parallel.enabled', True):
            logger.info("Parallel processing is disabled, using sequential processing")
            return [func(item, *args, **kwargs) for item in items]
        
        # Tạo partial function với các tham số bổ sung
        process_func = partial(func, *args, **kwargs) if args or kwargs else func
        
        # Xử lý song song
        start_time = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            results = list(executor.map(process_func, items))
        
        elapsed = time.time() - start_time
        logger.info(f"Processed {len(items)} items in {elapsed:.2f} seconds using {self.max_workers} workers")
        
        return results
    
    def process_batch(self, func: Callable[[List[T]], List[R]], items: List[T], 
                      batch_size: Optional[int] = None, *args, **kwargs) -> List[R]:
        """
        Xử lý song song theo batch
        
        Args:
            func (Callable): Hàm xử lý mỗi batch
            items (List): Danh sách các item cần xử lý
            batch_size (int, optional): Kích thước batch. Nếu None, sẽ lấy từ cấu hình.
            *args, **kwargs: Các tham số bổ sung cho func
        
        Returns:
            List: Danh sách kết quả
        """
        if not items:
            return []
        
        if batch_size is None:
            batch_size = config.get('processing.batch_size', 5)
        
        # Chia thành các batch
        batches = [items[i:i+batch_size] for i in range(0, len(items), batch_size)]
        logger.info(f"Split {len(items)} items into {len(batches)} batches of size {batch_size}")
        
        if not config.get('processing.parallel.enabled', True) or len(batches) == 1:
            # Xử lý tuần tự
            results = []
            for batch in batches:
                batch_results = func(batch, *args, **kwargs)
                results.extend(batch_results)
            return results
        
        # Tạo partial function với các tham số bổ sung
        process_func = partial(func, *args, **kwargs) if args or kwargs else func
        
        # Xử lý song song các batch
        start_time = time.time()
        all_results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_batch = {executor.submit(process_func, batch): i for i, batch in enumerate(batches)}
            
            for future in concurrent.futures.as_completed(future_to_batch):
                batch_index = future_to_batch[future]
                try:
                    batch_results = future.result()
                    all_results.extend(batch_results)
                    logger.info(f"Completed batch {batch_index+1}/{len(batches)} with {len(batch_results)} results")
                except Exception as e:
                    logger.error(f"Error processing batch {batch_index+1}/{len(batches)}: {e}")
        
        elapsed = time.time() - start_time
        logger.info(f"Processed {len(items)} items in {len(batches)} batches in {elapsed:.2f} seconds")
        
        return all_results


async def process_async(func: Callable[..., Any], items: List[Any], 
                       max_concurrency: int = 5, *args, **kwargs) -> List[Any]:
    """
    Xử lý bất đồng bộ một danh sách các item
    
    Args:
        func (Callable): Hàm xử lý mỗi item (có thể là coroutine hoặc hàm thông thường)
        items (List): Danh sách các item cần xử lý
        max_concurrency (int): Số lượng tác vụ đồng thời tối đa
        *args, **kwargs: Các tham số bổ sung cho func
    
    Returns:
        List: Danh sách kết quả
    """
    if not items:
        return []
    
    semaphore = asyncio.Semaphore(max_concurrency)
    results = []
    
    async def process_item(item):
        async with semaphore:
            # Kiểm tra xem func có phải là coroutine không
            if asyncio.iscoroutinefunction(func):
                return await func(item, *args, **kwargs)
            else:
                # Nếu không phải coroutine, chạy trong thread pool
                loop = asyncio.get_event_loop()
                return await loop.run_in_executor(
                    None, lambda: func(item, *args, **kwargs))
    
    # Tạo và chạy các task
    tasks = [process_item(item) for item in items]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Xử lý kết quả, lọc ra các exception
    processed_results = []
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            logger.error(f"Error processing item {i}: {result}")
        else:
            processed_results.append(result)
    
    return processed_results


# Singleton instance
_processor_instance = None


def get_processor(max_workers: Optional[int] = None) -> ParallelProcessor:
    """Lấy instance của ParallelProcessor"""
    global _processor_instance
    
    if _processor_instance is None:
        _processor_instance = ParallelProcessor(max_workers)
    
    return _processor_instance