import os
import json
import pickle
import hashlib
from typing import Any, Dict, List, Optional, Union, Callable
from datetime import datetime, timedelta

from .logger import get_logger

logger = get_logger('cache')


class FileCache:
    """Lớp quản lý cache cho các file đã xử lý"""
    
    def __init__(self, cache_dir: str = '.cache', expiration_days: int = 7):
        """
        Khởi tạo FileCache
        
        Args:
            cache_dir (str): Thư mục lưu trữ cache
            expiration_days (int): Số ngày hết hạn cache
        """
        self.cache_dir = cache_dir
        self.expiration_days = expiration_days
        
        # Tạo thư mục cache nếu chưa tồn tại
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
        
        # Tạo file index.json nếu chưa tồn tại
        self.index_file = os.path.join(cache_dir, 'index.json')
        if not os.path.exists(self.index_file):
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)
        
        # Load index
        self.index = self._load_index()
        
        # Cleanup expired cache
        self._cleanup_expired()
    
    def _load_index(self) -> Dict[str, Dict[str, Any]]:
        """Load index từ file"""
        try:
            with open(self.index_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            logger.warning(f"Could not load cache index from {self.index_file}, creating new index")
            return {}
    
    def _save_index(self) -> None:
        """Lưu index vào file"""
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(self.index, f)
    
    def _get_cache_key(self, file_path: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Tạo cache key từ file path và metadata"""
        # Lấy thời gian sửa đổi cuối cùng của file
        if os.path.exists(file_path):
            mtime = os.path.getmtime(file_path)
        else:
            mtime = 0
        
        # Tạo key từ file path, mtime và metadata
        key_data = {
            'file_path': file_path,
            'mtime': mtime
        }
        
        if metadata:
            key_data.update(metadata)
        
        # Tạo hash từ key_data
        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def _get_cache_file_path(self, cache_key: str) -> str:
        """Lấy đường dẫn đến file cache từ cache key"""
        return os.path.join(self.cache_dir, f"{cache_key}.pkl")
    
    def _cleanup_expired(self) -> None:
        """Xóa các cache đã hết hạn"""
        now = datetime.now()
        expired_keys = []
        
        for key, info in self.index.items():
            last_accessed = datetime.fromisoformat(info['last_accessed'])
            if now - last_accessed > timedelta(days=self.expiration_days):
                expired_keys.append(key)
        
        for key in expired_keys:
            self.invalidate(key)
        
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
    
    def get(self, file_path: str, metadata: Optional[Dict[str, Any]] = None) -> Optional[Any]:
        """Lấy dữ liệu từ cache"""
        cache_key = self._get_cache_key(file_path, metadata)
        
        if cache_key not in self.index:
            return None
        
        cache_file = self._get_cache_file_path(cache_key)
        if not os.path.exists(cache_file):
            # Cache file không tồn tại, xóa khỏi index
            del self.index[cache_key]
            self._save_index()
            return None
        
        try:
            with open(cache_file, 'rb') as f:
                data = pickle.load(f)
            
            # Cập nhật thời gian truy cập
            self.index[cache_key]['last_accessed'] = datetime.now().isoformat()
            self._save_index()
            
            logger.info(f"Cache hit for {file_path}")
            return data
        except Exception as e:
            logger.error(f"Error loading cache for {file_path}: {e}")
            return None
    
    def set(self, file_path: str, data: Any, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Lưu dữ liệu vào cache"""
        cache_key = self._get_cache_key(file_path, metadata)
        cache_file = self._get_cache_file_path(cache_key)
        
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(data, f)
            
            # Cập nhật index
            self.index[cache_key] = {
                'file_path': file_path,
                'created': datetime.now().isoformat(),
                'last_accessed': datetime.now().isoformat(),
                'metadata': metadata
            }
            self._save_index()
            
            logger.info(f"Cached data for {file_path}")
            return cache_key
        except Exception as e:
            logger.error(f"Error caching data for {file_path}: {e}")
            return ""
    
    def invalidate(self, cache_key: str) -> bool:
        """Xóa cache theo key"""
        if cache_key not in self.index:
            return False
        
        cache_file = self._get_cache_file_path(cache_key)
        if os.path.exists(cache_file):
            try:
                os.remove(cache_file)
            except Exception as e:
                logger.error(f"Error removing cache file {cache_file}: {e}")
        
        del self.index[cache_key]
        self._save_index()
        
        return True
    
    def invalidate_by_path(self, file_path: str) -> int:
        """Xóa tất cả cache liên quan đến file path"""
        keys_to_remove = []
        
        for key, info in self.index.items():
            if info['file_path'] == file_path:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            self.invalidate(key)
        
        return len(keys_to_remove)
    
    def clear(self) -> int:
        """Xóa tất cả cache"""
        count = 0
        for key in list(self.index.keys()):
            if self.invalidate(key):
                count += 1
        
        return count


def cached(cache_instance: FileCache, metadata_func: Optional[Callable] = None):
    """Decorator để cache kết quả của một hàm"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Lấy file path từ tham số đầu tiên
            if not args:
                return func(*args, **kwargs)
            
            file_path = args[0]
            if not isinstance(file_path, str):
                return func(*args, **kwargs)
            
            # Lấy metadata nếu có
            metadata = None
            if metadata_func:
                metadata = metadata_func(*args, **kwargs)
            
            # Thử lấy từ cache
            cached_result = cache_instance.get(file_path, metadata)
            if cached_result is not None:
                return cached_result
            
            # Thực thi hàm và cache kết quả
            result = func(*args, **kwargs)
            cache_instance.set(file_path, result, metadata)
            
            return result
        
        return wrapper
    
    return decorator