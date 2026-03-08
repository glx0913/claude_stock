"""市场行情接口

提供实时行情、五档买卖盘等市场数据接口
"""
from typing import Optional

import pandas as pd

from .base import AKShareBase


class Market(AKShareBase):
    """市场行情类"""

    def get_spot(self, use_cache: bool = True) -> pd.DataFrame:
        """获取沪深京A股实时行情

        Returns:
            DataFrame: 实时行情数据
            - 代码, 名称, 最新价, 涨跌幅, 涨跌额, 成交量, 成交额
            - 振幅, 最高, 最低, 今开, 昨收, 量比, 换手率
        """
        key = self._get_cache_key("spot")
        if use_cache:
            return self.get_cached(key, self._fetch_spot)
        return self._fetch_spot()

    def _fetch_spot(self) -> pd.DataFrame:
        """获取实时行情"""
        return self._retry_call(self.ak.stock_zh_a_spot_em)

    def get_bid_ask(self, symbol: str, use_cache: bool = True) -> pd.DataFrame:
        """获取五档买卖盘

        Args:
            symbol: 股票代码，如 '000001'

        Returns:
            DataFrame: 五档买卖盘数据
            - 卖一价到卖五价
            - 卖一到卖五的挂单量
            - 买一价到买五价
            - 买一到买五的挂单量
        """
        key = self._get_cache_key("bid_ask", symbol)
        if use_cache:
            return self.get_cached(key, lambda: self._fetch_bid_ask(symbol))
        return self._fetch_bid_ask(symbol)

    def _fetch_bid_ask(self, symbol: str) -> pd.DataFrame:
        """获取五档买卖盘"""
        return self._retry_call(self.ak.stock_bid_ask_em, symbol=symbol)

    def get_daily(self, symbol: str, start_date: str, end_date: str,
                  adjust: str = "qfq") -> pd.DataFrame:
        """获取日线行情

        Args:
            symbol: 股票代码，如 '000001'
            start_date: 开始日期，格式 'YYYYMMDD'
            end_date: 结束日期，格式 'YYYYMMDD'
            adjust: 复权类型，'qfq' 前复权, 'hfq' 后复权, '' 不复权

        Returns:
            DataFrame: 日线行情数据
            - 日期, 开盘, 收盘, 最高, 最低, 成交量, 成交额, 振幅, 涨跌幅, 涨跌额, 换手率
        """
        key = self._get_cache_key("daily", symbol, start_date, end_date, adjust)
        return self.get_cached(
            key,
            lambda: self._fetch_daily(symbol, start_date, end_date, adjust)
        )

    def _fetch_daily(self, symbol: str, start_date: str, end_date: str,
                     adjust: str) -> pd.DataFrame:
        """获取日线行情"""
        return self._retry_call(
            self.ak.stock_zh_a_daily,
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            adjust=adjust
        )

    def get_kline(self, symbol: str, period: str = "daily",
                  start_date: Optional[str] = None,
                  end_date: Optional[str] = None,
                  adjust: str = "qfq") -> pd.DataFrame:
        """获取K线数据

        Args:
            symbol: 股票代码，如 '000001'
            period: 周期类型，'daily' 日K, 'weekly' 周K, 'monthly' 月K
            start_date: 开始日期，格式 'YYYYMMDD'
            end_date: 结束日期，格式 'YYYYMMDD'
            adjust: 复权类型

        Returns:
            DataFrame: K线数据
        """
        if period == "daily":
            start = start_date or "20240101"
            end = end_date or "20250306"
            return self.get_daily(symbol, start, end, adjust)

        # 周K/月K
        key = self._get_cache_key("kline", symbol, period, start_date, end_date, adjust)
        return self.get_cached(
            key,
            lambda: self._fetch_kline(symbol, period, start_date, end_date, adjust)
        )

    def _fetch_kline(self, symbol: str, period: str,
                     start_date: Optional[str], end_date: Optional[str],
                     adjust: str) -> pd.DataFrame:
        """获取K线数据"""
        return self._retry_call(
            self.ak.stock_zh_a_hist,
            symbol=symbol,
            period=period,
            start_date=start_date,
            end_date=end_date,
            adjust=adjust
        )

    def get_minute(self, symbol: str, period: str = "1",
                   adjust: str = "qfq") -> pd.DataFrame:
        """获取分时数据

        Args:
            symbol: 股票代码，如 '000001'
            period: 分时周期，'1' 1分钟, '5' 5分钟, '15' 15分钟, '30' 30分钟, '60' 60分钟
            adjust: 复权类型

        Returns:
            DataFrame: 分时数据
            - 时间, 开盘, 收盘, 最高, 最低, 成交量, 成交额, 振幅, 涨跌幅, 涨跌额, 换手率
        """
        key = self._get_cache_key("minute", symbol, period, adjust)
        return self.get_cached(
            key,
            lambda: self._fetch_minute(symbol, period, adjust)
        )

    def _fetch_minute(self, symbol: str, period: str, adjust: str) -> pd.DataFrame:
        """获取分时数据"""
        return self._retry_call(
            self.ak.stock_zh_a_minute,
            symbol=symbol,
            period=period,
            adjust=adjust
        )