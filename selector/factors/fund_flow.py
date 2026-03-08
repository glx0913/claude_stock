"""资金流因子

提供主力净流入、超大单净流入、大单净流入等资金流因子。
"""
from typing import Any, Dict, Optional
import pandas as pd

from akshare_wrapper import FundFlow
from .base import Factor


class FundFlowData:
    """资金流数据单例

    统一管理资金流数据获取，避免重复请求。
    """
    _instance: Optional['FundFlowData'] = None
    _fund_flow: Optional[FundFlow] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._fund_flow = FundFlow()
        return cls._instance

    def get_individual(self, symbol: str) -> pd.DataFrame:
        """获取个股资金流向"""
        return self._fund_flow.get_individual(symbol)


class MainFlow(Factor):
    """主力净流入因子

    主力净流入 = 超大单净流入 + 大单净流入
    正值表示主力资金净流入，负值表示净流出。
    """
    name = "main_flow"
    category = "fund_flow"

    def __init__(self):
        super().__init__()
        self._data = FundFlowData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算主力净流入

        Args:
            symbol: 股票代码

        Returns:
            主力净流入金额（元），如果无法计算则返回 None
        """
        try:
            df = self._data.get_individual(symbol)
            if df is None or df.empty:
                return None

            # 主力净流入列名可能不同，尝试多种可能
            main_col = None
            for col in df.columns:
                col_lower = col.lower()
                if '主力净流入' in col or '主力净流入' in col_lower:
                    main_col = col
                    break

            if main_col is None:
                # 尝试从超大单和大单计算
                super_large_col = None
                large_col = None
                for col in df.columns:
                    col_lower = col.lower()
                    if '超大单净流入' in col or '超大单净流入' in col_lower:
                        super_large_col = col
                    if '大单净流入' in col or '大单净流入' in col_lower:
                        large_col = col

                if super_large_col and large_col:
                    value = df.iloc[0][super_large_col] + df.iloc[0][large_col]
                    return float(value) if pd.notna(value) else None

            if main_col:
                value = df.iloc[0][main_col]
                return float(value) if pd.notna(value) else None

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件

        默认条件：主力净流入 > 0
        """
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 0))


class SuperLargeFlow(Factor):
    """超大单净流入因子

    超大单净流入：成交额大于等于 100 万元的订单
    """
    name = "super_large_flow"
    category = "fund_flow"

    def __init__(self):
        super().__init__()
        self._data = FundFlowData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算超大单净流入

        Args:
            symbol: 股票代码

        Returns:
            超大单净流入金额（元），如果无法计算则返回 None
        """
        try:
            df = self._data.get_individual(symbol)
            if df is None or df.empty:
                return None

            # 查找超大单净流入列
            for col in df.columns:
                col_lower = col.lower()
                if '超大单净流入' in col or '超大单净流入' in col_lower:
                    value = df.iloc[0][col]
                    return float(value) if pd.notna(value) else None

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 0))


class LargeFlow(Factor):
    """大单净流入因子

    大单净流入：成交额大于等于 10 万元的订单
    """
    name = "large_flow"
    category = "fund_flow"

    def __init__(self):
        super().__init__()
        self._data = FundFlowData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算大单净流入

        Args:
            symbol: 股票代码

        Returns:
            大单净流入金额（元），如果无法计算则返回 None
        """
        try:
            df = self._data.get_individual(symbol)
            if df is None or df.empty:
                return None

            # 查找大单净流入列
            for col in df.columns:
                col_lower = col.lower()
                if '大单净流入' in col and '超大单' not in col:
                    value = df.iloc[0][col]
                    return float(value) if pd.notna(value) else None

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 0))


class MediumFlow(Factor):
    """中单净流入因子

    中单净流入：成交额大于等于 5 万元的订单
    """
    name = "medium_flow"
    category = "fund_flow"

    def __init__(self):
        super().__init__()
        self._data = FundFlowData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算中单净流入

        Args:
            symbol: 股票代码

        Returns:
            中单净流入金额（元），如果无法计算则返回 None
        """
        try:
            df = self._data.get_individual(symbol)
            if df is None or df.empty:
                return None

            # 查找中单净流入列
            for col in df.columns:
                col_lower = col.lower()
                if '中单净流入' in col:
                    value = df.iloc[0][col]
                    return float(value) if pd.notna(value) else None

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 0))


class SmallFlow(Factor):
    """小单净流入因子

    小单净流入：成交额小于 5 万元的订单
    """
    name = "small_flow"
    category = "fund_flow"

    def __init__(self):
        super().__init__()
        self._data = FundFlowData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算小单净流入

        Args:
            symbol: 股票代码

        Returns:
            小单净流入金额（元），如果无法计算则返回 None
        """
        try:
            df = self._data.get_individual(symbol)
            if df is None or df.empty:
                return None

            # 查找小单净流入列
            for col in df.columns:
                col_lower = col.lower()
                if '小单净流入' in col:
                    value = df.iloc[0][col]
                    return float(value) if pd.notna(value) else None

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 0))