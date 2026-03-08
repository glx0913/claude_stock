"""龙虎榜接口

提供龙虎榜详情、股票统计等接口
"""
from typing import Optional

import pandas as pd

from .base import AKShareBase


class LHB(AKShareBase):
    """龙虎榜类"""

    def get_detail(self, date: str, use_cache: bool = True) -> pd.DataFrame:
        """获取龙虎榜详情

        Args:
            date: 日期，格式 'YYYYMMDD'

        Returns:
            DataFrame: 龙虎榜详情数据
            - 股票代码, 股票名称, 收盘价, 涨跌幅, 龙虎榜净买入额
            - 龙虎榜买入额, 龙虎榜卖出额, 净买入额等
        """
        key = self._get_cache_key("lhb_detail", date)
        if use_cache:
            return self.get_cached(key, lambda: self._fetch_detail(date))
        return self._fetch_detail(date)

    def _fetch_detail(self, date: str) -> pd.DataFrame:
        """获取龙虎榜详情"""
        return self._retry_call(self.ak.stock_lhb_detail_em, date=date)

    def get_stock_statistic(self, date: str, use_cache: bool = True) -> pd.DataFrame:
        """获取龙虎榜股票统计

        Args:
            date: 日期，格式 'YYYYMMDD'

        Returns:
            DataFrame: 龙虎榜股票统计数据
        """
        key = self._get_cache_key("lhb_statistic", date)
        if use_cache:
            return self.get_cached(
                key, lambda: self._fetch_stock_statistic(date)
            )
        return self._fetch_stock_statistic(date)

    def _fetch_stock_statistic(self, date: str) -> pd.DataFrame:
        """获取龙虎榜股票统计"""
        return self._retry_call(
            self.ak.stock_lhb_stock_statistic_em,
            date=date
        )

    def get_institution_trade(self, date: str,
                              use_cache: bool = True) -> pd.DataFrame:
        """获取龙虎榜机构买卖

        Args:
            date: 日期，格式 'YYYYMMDD'

        Returns:
            DataFrame: 龙虎榜机构买卖数据
        """
        key = self._get_cache_key("lhb_institution", date)
        if use_cache:
            return self.get_cached(
                key, lambda: self._fetch_institution_trade(date)
            )
        return self._fetch_institution_trade(date)

    def _fetch_institution_trade(self, date: str) -> pd.DataFrame:
        """获取龙虎榜机构买卖"""
        return self._retry_call(
            self.ak.stock_lhb_institution_trade_em,
            date=date
        )