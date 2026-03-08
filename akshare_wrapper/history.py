"""历史数据接口

提供历史K线、分钟级历史、逐笔成交等接口
"""
from typing import Optional

import pandas as pd

from .base import AKShareBase


class History(AKShareBase):
    """历史数据类"""

    def get_hist_minute(self, symbol: str, period: str = "1",
                        start_date: Optional[str] = None,
                        end_date: Optional[str] = None,
                        adjust: str = "qfq") -> pd.DataFrame:
        """获取分钟级历史数据

        Args:
            symbol: 股票代码，如 '000001'
            period: 分钟周期，'1', '5', '15', '30', '60'
            start_date: 开始日期，格式 'YYYY-MM-DD HH:MM:SS'
            end_date: 结束日期，格式 'YYYY-MM-DD HH:MM:SS'
            adjust: 复权类型

        Returns:
            DataFrame: 分钟级历史数据
        """
        key = self._get_cache_key("hist_min", symbol, period, start_date, end_date, adjust)
        return self.get_cached(
            key,
            lambda: self._fetch_hist_minute(symbol, period, start_date, end_date, adjust)
        )

    def _fetch_hist_minute(self, symbol: str, period: str,
                           start_date: Optional[str],
                           end_date: Optional[str],
                           adjust: str) -> pd.DataFrame:
        """获取分钟级历史数据"""
        return self._retry_call(
            self.ak.stock_zh_a_hist_min_em,
            symbol=symbol,
            period=period,
            start_date=start_date,
            end_date=end_date,
            adjust=adjust
        )

    def get_tick(self, symbol: str, date: str, use_cache: bool = True) -> pd.DataFrame:
        """获取逐笔成交

        Args:
            symbol: 股票代码，如 '000001'
            date: 日期，格式 'YYYYMMDD'

        Returns:
            DataFrame: 逐笔成交数据
            - 时间, 成交价, 成交量, 成交额, 性质
        """
        key = self._get_cache_key("tick", symbol, date)
        if use_cache:
            return self.get_cached(key, lambda: self._fetch_tick(symbol, date))
        return self._fetch_tick(symbol, date)

    def _fetch_tick(self, symbol: str, date: str) -> pd.DataFrame:
        """获取逐笔成交"""
        return self._retry_call(
            self.ak.stock_zh_a_tick_tx,
            symbol=symbol,
            date=date
        )

    def get_tick_ajax(self, symbol: str, date: str,
                      use_cache: bool = True) -> pd.DataFrame:
        """获取逐笔成交(AJAX接口)

        Args:
            symbol: 股票代码，如 '000001'
            date: 日期，格式 'YYYYMMDD'

        Returns:
            DataFrame: 逐笔成交数据
        """
        key = self._get_cache_key("tick_ajax", symbol, date)
        if use_cache:
            return self.get_cached(key, lambda: self._fetch_tick_ajax(symbol, date))
        return self._fetch_tick_ajax(symbol, date)

    def _fetch_tick_ajax(self, symbol: str, date: str) -> pd.DataFrame:
        """获取逐笔成交(AJAX接口)"""
        return self._retry_call(
            self.ak.stock_zh_a_tick_ajax,
            symbol=symbol,
            date=date
        )