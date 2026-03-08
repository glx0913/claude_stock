"""个股信息接口

提供个股基本信息、公司概况等接口
"""
import pandas as pd

from .base import AKShareBase


class Stock(AKShareBase):
    """个股信息类"""

    def get_info(self, symbol: str, use_cache: bool = True) -> pd.DataFrame:
        """获取个股基本信息

        Args:
            symbol: 股票代码，如 '000001'

        Returns:
            DataFrame: 个股基本信息
            - 代码, 名称, 上市日期, 总股本, 流通股本
            - 所在行业, 所属板块, 公司简介等
        """
        key = self._get_cache_key("stock_info", symbol)
        if use_cache:
            return self.get_cached(key, lambda: self._fetch_info(symbol))
        return self._fetch_info(symbol)

    def _fetch_info(self, symbol: str) -> pd.DataFrame:
        """获取个股基本信息"""
        return self._retry_call(self.ak.stock_individual_info_em, symbol=symbol)

    def get_basic_info(self, symbol: str, use_cache: bool = True) -> pd.DataFrame:
        """获取公司概况

        Args:
            symbol: 股票代码，如 '000001'

        Returns:
            DataFrame: 公司概况数据
            - 公司名称, 英文名称, 成立日期, 上市日期
            - 注册资本, 所在省份, 所在城市, 主营业务
            - 简介等
        """
        key = self._get_cache_key("basic_info", symbol)
        if use_cache:
            return self.get_cached(key, lambda: self._fetch_basic_info(symbol))
        return self._fetch_basic_info(symbol)

    def _fetch_basic_info(self, symbol: str) -> pd.DataFrame:
        """获取公司概况"""
        return self._retry_call(
            self.ak.stock_individual_basic_info_xq,
            symbol=symbol
        )

    def get_industry(self, symbol: str, use_cache: bool = True) -> pd.DataFrame:
        """获取所属行业

        Args:
            symbol: 股票代码，如 '000001'

        Returns:
            DataFrame: 所属行业数据
        """
        key = self._get_cache_key("industry", symbol)
        if use_cache:
            return self.get_cached(key, lambda: self._fetch_industry(symbol))
        return self._fetch_industry(symbol)

    def _fetch_industry(self, symbol: str) -> pd.DataFrame:
        """获取所属行业"""
        return self._retry_call(
            self.ak.stock_individual_fund_flow,
            symbol=symbol
        )

    def get_realtime_quotes(self, symbols: list,
                            use_cache: bool = True) -> pd.DataFrame:
        """批量获取实时行情

        Args:
            symbols: 股票代码列表，如 ['000001', '000002']

        Returns:
            DataFrame: 批量实时行情数据
        """
        # 股票代码需要转换格式
        symbols_str = ",".join(symbols)
        key = self._get_cache_key("realtime_quotes", symbols_str)
        if use_cache:
            return self.get_cached(
                key, lambda: self._fetch_realtime_quotes(symbols)
            )
        return self._fetch_realtime_quotes(symbols)

    def _fetch_realtime_quotes(self, symbols: list) -> pd.DataFrame:
        """批量获取实时行情"""
        return self._retry_call(
            self.ak.stock_zh_a_spot_em,
            symbol=",".join(symbols) if isinstance(symbols, list) else symbols
        )