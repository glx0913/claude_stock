"""资金流接口

提供个股资金流向、市场资金流向等接口
"""
from typing import Optional

import pandas as pd

from .base import AKShareBase


class FundFlow(AKShareBase):
    """资金流类"""

    def get_individual(self, symbol: str, market: str = "main",
                       use_cache: bool = True) -> pd.DataFrame:
        """获取个股资金流向

        Args:
            symbol: 股票代码，如 '000001'
            market: 市场类型，'main' 主板, 'cn' 中小板, 'gem' 创业板, 'default' 默认

        Returns:
            DataFrame: 个股资金流向数据
            - 日期, 主力净流入, 超大单净流入, 大单净流入, 中单净流入, 小单净流入
        """
        key = self._get_cache_key("fund_flow_ind", symbol, market)
        if use_cache:
            return self.get_cached(
                key, lambda: self._fetch_individual(symbol, market)
            )
        return self._fetch_individual(symbol, market)

    def _fetch_individual(self, symbol: str, market: str) -> pd.DataFrame:
        """获取个股资金流向"""
        return self._retry_call(
            self.ak.stock_fund_flow_individual,
            symbol=symbol,
            market=market
        )

    def get_market(self, use_cache: bool = True) -> pd.DataFrame:
        """获取市场资金流向

        Returns:
            DataFrame: 市场资金流向数据
            - 日期, 主力净流入, 超大单净流入, 大单净流入, 中单净流入, 小单净流入
            - 沪市净流入, 深市净流入, 创业板净流入等
        """
        key = self._get_cache_key("market_fund_flow")
        if use_cache:
            return self.get_cached(key, self._fetch_market)
        return self._fetch_market()

    def _fetch_market(self) -> pd.DataFrame:
        """获取市场资金流向"""
        return self._retry_call(self.ak.stock_market_fund_flow)

    def get_market_hist(self, symbol: str = "全市场",
                        use_cache: bool = True) -> pd.DataFrame:
        """获取历史市场资金流向

        Args:
            symbol: 市场类型，'全市场'（默认）, '沪市', '深市', '创业板', '科创板', '北交所'

        Returns:
            DataFrame: 历史市场资金流向数据
        """
        key = self._get_cache_key("market_fund_flow_hist", symbol)
        if use_cache:
            return self.get_cached(
                key, lambda: self._fetch_market_hist(symbol)
            )
        return self._fetch_market_hist(symbol)

    def _fetch_market_hist(self, symbol: str) -> pd.DataFrame:
        """获取历史市场资金流向"""
        return self._retry_call(
            self.ak.stock_market_fund_flow_hist,
            symbol=symbol
        )