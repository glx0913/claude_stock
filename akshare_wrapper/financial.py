"""财务数据接口

提供资产负债表、利润表、现金流量表等财务接口
"""
from typing import Optional

import pandas as pd

from .base import AKShareBase


class Financial(AKShareBase):
    """财务数据类"""

    def get_balance_sheet(self, symbol: str,
                          indicator: str = "按报告期",
                          use_cache: bool = True) -> pd.DataFrame:
        """获取资产负债表

        Args:
            symbol: 股票代码，如 '000001'
            indicator: 指标类型，'按报告期'（默认）, '按年度', '按单季度'

        Returns:
            DataFrame: 资产负债表数据
            - 报告期, 流动资产, 非流动资产, 流动负债, 非流动负债, 所有者权益等
        """
        key = self._get_cache_key("balance_sheet", symbol, indicator)
        if use_cache:
            return self.get_cached(
                key, lambda: self._fetch_balance_sheet(symbol, indicator)
            )
        return self._fetch_balance_sheet(symbol, indicator)

    def _fetch_balance_sheet(self, symbol: str, indicator: str) -> pd.DataFrame:
        """获取资产负债表"""
        return self._retry_call(
            self.ak.stock_zcfz_em,
            symbol=symbol,
            indicator=indicator
        )

    def get_income(self, symbol: str,
                   indicator: str = "按报告期",
                   use_cache: bool = True) -> pd.DataFrame:
        """获取利润表

        Args:
            symbol: 股票代码，如 '000001'
            indicator: 指标类型，'按报告期'（默认）, '按年度', '按单季度'

        Returns:
            DataFrame: 利润表数据
            - 报告期, 营业收入, 营业成本, 营业利润, 净利润等
        """
        key = self._get_cache_key("income", symbol, indicator)
        if use_cache:
            return self.get_cached(
                key, lambda: self._fetch_income(symbol, indicator)
            )
        return self._fetch_income(symbol, indicator)

    def _fetch_income(self, symbol: str, indicator: str) -> pd.DataFrame:
        """获取利润表"""
        return self._retry_call(
            self.ak.stock_lrb_em,
            symbol=symbol,
            indicator=indicator
        )

    def get_cash_flow(self, symbol: str,
                      indicator: str = "按报告期",
                      use_cache: bool = True) -> pd.DataFrame:
        """获取现金流量表

        Args:
            symbol: 股票代码，如 '000001'
            indicator: 指标类型，'按报告期'（默认）, '按年度', '按单季度'

        Returns:
            DataFrame: 现金流量表数据
            - 报告期, 经营活动产生的现金流量净额, 投资活动产生的现金流量净额等
        """
        key = self._get_cache_key("cash_flow", symbol, indicator)
        if use_cache:
            return self.get_cached(
                key, lambda: self._fetch_cash_flow(symbol, indicator)
            )
        return self._fetch_cash_flow(symbol, indicator)

    def _fetch_cash_flow(self, symbol: str, indicator: str) -> pd.DataFrame:
        """获取现金流量表"""
        return self._retry_call(
            self.ak.stock_xjll_em,
            symbol=symbol,
            indicator=indicator
        )

    def get_dividend(self, symbol: str, use_cache: bool = True) -> pd.DataFrame:
        """获取分红送转

        Args:
            symbol: 股票代码，如 '000001'

        Returns:
            DataFrame: 分红送转数据
            - 公告日期, 送转股比例, 配股比例, 派息比例等
        """
        key = self._get_cache_key("dividend", symbol)
        if use_cache:
            return self.get_cached(key, lambda: self._fetch_dividend(symbol))
        return self._fetch_dividend(symbol)

    def _fetch_dividend(self, symbol: str) -> pd.DataFrame:
        """获取分红送转"""
        return self._retry_call(self.ak.stock_fhps_em, symbol=symbol)

    def get_financial_analysis(self, symbol: str,
                               use_cache: bool = True) -> pd.DataFrame:
        """获取财务指标分析

        Args:
            symbol: 股票代码，如 '000001'

        Returns:
            DataFrame: 财务指标分析数据
            - 报告期, 每股收益, 净资产收益率, 资产负债率等
        """
        key = self._get_cache_key("financial_analysis", symbol)
        if use_cache:
            return self.get_cached(
                key, lambda: self._fetch_financial_analysis(symbol)
            )
        return self._fetch_financial_analysis(symbol)

    def _fetch_financial_analysis(self, symbol: str) -> pd.DataFrame:
        """获取财务指标分析"""
        return self._retry_call(
            self.ak.stock_financial_analysis_indicator_em,
            symbol=symbol
        )