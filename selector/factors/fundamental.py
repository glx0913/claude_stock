"""基本面因子

提供 PE、PB、ROE、毛利率、净利率、营收增长率等基本面因子。
"""
from typing import Any, Dict, Optional
import pandas as pd

from akshare_wrapper import Financial
from .base import Factor


class FinancialData:
    """财务数据单例

    统一管理财务数据获取，避免重复请求。
    """
    _instance: Optional['FinancialData'] = None
    _financial: Optional[Financial] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._financial = Financial()
        return cls._instance

    def get_financial_analysis(self, symbol: str) -> pd.DataFrame:
        """获取财务指标分析"""
        return self._financial.get_financial_analysis(symbol)

    def get_income(self, symbol: str) -> pd.DataFrame:
        """获取利润表"""
        return self._financial.get_income(symbol)


class PE(Factor):
    """市盈率因子 (Price-to-Earnings Ratio)

    市盈率 = 股价 / 每股收益
    较低的 PE 通常表示股票被低估（需要结合行业判断）。
    """
    name = "pe"
    category = "fundamental"

    def __init__(self):
        super().__init__()
        self._data = FinancialData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算 PE

        Args:
            symbol: 股票代码

        Returns:
            市盈率，如果无法计算则返回 None
        """
        try:
            df = self._data.get_financial_analysis(symbol)
            if df is None or df.empty:
                return None

            # 尝试获取市盈率
            for col in df.columns:
                if '市盈率' in col or 'PE' in col.upper():
                    value = df.iloc[0][col]
                    if pd.notna(value) and value > 0:
                        return float(value)

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", "<"),
                           condition.get("value", 20))


class PB(Factor):
    """市净率因子 (Price-to-Book Ratio)

    市净率 = 股价 / 每股净资产
    较低的 PB 通常表示股票被低估。
    """
    name = "pb"
    category = "fundamental"

    def __init__(self):
        super().__init__()
        self._data = FinancialData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算 PB

        Args:
            symbol: 股票代码

        Returns:
            市净率，如果无法计算则返回 None
        """
        try:
            df = self._data.get_financial_analysis(symbol)
            if df is None or df.empty:
                return None

            # 尝试获取市净率
            for col in df.columns:
                if '市净率' in col or 'PB' in col.upper():
                    value = df.iloc[0][col]
                    if pd.notna(value) and value > 0:
                        return float(value)

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", "<"),
                           condition.get("value", 3))


class ROE(Factor):
    """净资产收益率因子 (Return on Equity)

    ROE = 净利润 / 股东权益
    较高的 ROE 表示公司运用股东资本效率高。
    """
    name = "roe"
    category = "fundamental"

    def __init__(self):
        super().__init__()
        self._data = FinancialData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算 ROE

        Args:
            symbol: 股票代码

        Returns:
            净资产收益率（百分比），如果无法计算则返回 None
        """
        try:
            df = self._data.get_financial_analysis(symbol)
            if df is None or df.empty:
                return None

            # 尝试获取净资产收益率
            for col in df.columns:
                if '净资产收益率' in col or 'ROE' in col.upper():
                    value = df.iloc[0][col]
                    if pd.notna(value):
                        return float(value)

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 10))


class GrossMargin(Factor):
    """毛利率因子 (Gross Margin)

    毛利率 = (营业收入 - 营业成本) / 营业收入
    较高的毛利率表示公司产品有较强的竞争力。
    """
    name = "gross_margin"
    category = "fundamental"

    def __init__(self):
        super().__init__()
        self._data = FinancialData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算毛利率

        Args:
            symbol: 股票代码

        Returns:
            毛利率（百分比），如果无法计算则返回 None
        """
        try:
            df = self._data.get_financial_analysis(symbol)
            if df is None or df.empty:
                return None

            # 尝试获取毛利率
            for col in df.columns:
                if '毛利率' in col:
                    value = df.iloc[0][col]
                    if pd.notna(value):
                        return float(value)

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 20))


class NetMargin(Factor):
    """净利率因子 (Net Profit Margin)

    净利率 = 净利润 / 营业收入
    较高的净利率表示公司盈利能力较强。
    """
    name = "net_margin"
    category = "fundamental"

    def __init__(self):
        super().__init__()
        self._data = FinancialData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算净利率

        Args:
            symbol: 股票代码

        Returns:
            净利率（百分比），如果无法计算则返回 None
        """
        try:
            df = self._data.get_financial_analysis(symbol)
            if df is None or df.empty:
                return None

            # 尝试获取净利率
            for col in df.columns:
                if '净利率' in col or '净利润率' in col:
                    value = df.iloc[0][col]
                    if pd.notna(value):
                        return float(value)

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 5))


class RevenueGrowth(Factor):
    """营收增长率因子 (Revenue Growth Rate)

    营收增长率 = (本期营业收入 - 上期营业收入) / 上期营业收入
    较高的营收增长率表示公司业务在快速增长。
    """
    name = "revenue_growth"
    category = "fundamental"

    def __init__(self):
        super().__init__()
        self._data = FinancialData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算营收增长率

        Args:
            symbol: 股票代码

        Returns:
            营收增长率（百分比），如果无法计算则返回 None
        """
        try:
            df = self._data.get_income(symbol)
            if df is None or df.empty or len(df) < 2:
                return None

            # 获取最近两个报告期的营业收入
            revenue_col = None
            for col in df.columns:
                if '营业收入' in col:
                    revenue_col = col
                    break

            if revenue_col is None:
                return None

            current = df.iloc[0][revenue_col]
            previous = df.iloc[1][revenue_col]

            if pd.notna(current) and pd.notna(previous) and previous != 0:
                return float((current - previous) / abs(previous) * 100)

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 10))