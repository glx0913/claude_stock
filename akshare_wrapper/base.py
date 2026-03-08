"""AKShare 封装基础模块

提供缓存、重试、错误处理等基础功能
"""
import hashlib
import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional, TypeVar, Callable

import pandas as pd

T = TypeVar('T')

# 缓存目录
CACHE_DIR = Path(__file__).parent.parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)


class Cache:
    """磁盘缓存"""

    def __init__(self, ttl: int = 300):
        """初始化缓存

        Args:
            ttl: 缓存过期时间(秒)，默认 5 分钟
        """
        self.ttl = ttl
        self._cache_dir = CACHE_DIR

    def _get_cache_path(self, key: str) -> Path:
        """获取缓存文件路径"""
        hash_key = hashlib.md5(key.encode()).hexdigest()
        return self._cache_dir / f"{hash_key}.json"

    def get(self, key: str) -> Optional[pd.DataFrame]:
        """获取缓存

        Args:
            key: 缓存键

        Returns:
            缓存的数据，如果不存在或过期返回 None
        """
        cache_path = self._get_cache_path(key)
        if not cache_path.exists():
            return None

        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 检查是否过期
            cache_time = data.get('timestamp', 0)
            if time.time() - cache_time > self.ttl:
                return None

            return pd.DataFrame(data.get('data', []))
        except (json.JSONDecodeError, KeyError):
            return None

    def set(self, key: str, df: pd.DataFrame) -> None:
        """设置缓存

        Args:
            key: 缓存键
            df: 要缓存的数据
        """
        cache_path = self._get_cache_path(key)

        # 转换为字典列表
        if hasattr(df, 'to_dict'):
            data = df.to_dict('records')
        else:
            data = df

        cache_data = {
            'timestamp': time.time(),
            'data': data
        }

        with open(cache_path, 'w', encoding='utf-8') as f:
            json.dump(cache_data, f, ensure_ascii=False, indent=2)

    def clear(self) -> None:
        """清除所有缓存"""
        for cache_file in self._cache_dir.glob("*.json"):
            cache_file.unlink()


class RetryError(Exception):
    """重试次数过多异常"""
    pass


class AKShareBase:
    """AKShare 封装基类"""

    def __init__(self, cache_ttl: int = 300, max_retries: int = 3):
        """初始化

        Args:
            cache_ttl: 缓存过期时间(秒)
            max_retries: 最大重试次数
        """
        self.cache = Cache(ttl=cache_ttl)
        self.max_retries = max_retries
        self._import_akshare()

    def _import_akshare(self) -> None:
        """导入 akshare 模块"""
        try:
            import akshare as ak
            self.ak = ak
        except ImportError:
            raise ImportError("请安装 akshare: pip install akshare")

    def _retry_call(self, func: Callable[..., T], *args, **kwargs) -> T:
        """带重试的调用

        Args:
            func: 要调用的函数
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            函数返回值

        Raises:
            RetryError: 重试次数过多
        """
        last_error = None

        for attempt in range(self.max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    time.sleep(1 * (attempt + 1))  # 递增等待时间
                    continue
                raise RetryError(f"重试 {self.max_retries} 次后仍失败: {e}") from last_error

        raise RetryError(f"重试 {self.max_retries} 次后仍失败: {last_error}") from last_error

    def _get_cache_key(self, prefix: str, *args, **kwargs) -> str:
        """生成缓存键

        Args:
            prefix: 前缀
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            缓存键
        """
        parts = [prefix]
        parts.extend(str(arg) for arg in args)
        parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
        return ":".join(parts)

    def get_cached(self, key: str, fetch_func: Callable[[], pd.DataFrame]) -> pd.DataFrame:
        """获取缓存数据，如不存在则请求

        Args:
            key: 缓存键
            fetch_func: 数据获取函数

        Returns:
            DataFrame 数据
        """
        # 尝试从缓存获取
        cached = self.cache.get(key)
        if cached is not None and not cached.empty:
            return cached

        # 请求新数据
        df = fetch_func()
        if not df.empty:
            self.cache.set(key, df)

        return df