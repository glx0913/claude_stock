"""因子基类

定义所有因子的抽象接口。
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
import pandas as pd


class Factor(ABC):
    """因子基类

    所有因子必须继承此类并实现抽象方法。

    属性:
        name: 因子名称
        category: 因子类别 (fundamental/fund_flow/technical)
    """

    name: str = "base_factor"
    category: str = "base"

    def __init__(self):
        """初始化因子"""
        self._cache: Dict[str, Any] = {}

    @abstractmethod
    def calculate(self, symbol: str) -> Any:
        """计算因子值

        Args:
            symbol: 股票代码，如 '000001'

        Returns:
            因子值，类型因因子而异
        """
        pass

    @abstractmethod
    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件

        Args:
            value: 因子值
            condition: 条件字典，包含:
                - op: 操作符 (>, <, >=, <=, ==, !=, between)
                - value: 阈值或值
                - second_value: 当 op 为 between 时的第二个阈值

        Returns:
            是否满足条件
        """
        pass

    def get_value(self, symbol: str, use_cache: bool = True) -> Any:
        """获取因子值，带缓存

        Args:
            symbol: 股票代码
            use_cache: 是否使用缓存

        Returns:
            因子值
        """
        if use_cache and symbol in self._cache:
            return self._cache[symbol]

        value = self.calculate(symbol)
        if use_cache:
            self._cache[symbol] = value
        return value

    def clear_cache(self):
        """清除缓存"""
        self._cache.clear()

    @staticmethod
    def compare(value: Any, op: str, target: Any, second_target: Any = None) -> bool:
        """比较操作

        Args:
            value: 比较值
            op: 操作符
            target: 目标值
            second_target: 第二个目标值（用于 between）

        Returns:
            比较结果
        """
        if value is None:
            return False

        try:
            value = float(value)
            target = float(target) if target is not None else None
            second_target = float(second_target) if second_target is not None else None
        except (TypeError, ValueError):
            return False

        if op == ">":
            return value > target
        elif op == "<":
            return value < target
        elif op == ">=":
            return value >= target
        elif op == "<=":
            return value <= target
        elif op == "==":
            return value == target
        elif op == "!=":
            return value != target
        elif op == "between":
            if second_target is None:
                return False
            return min(target, second_target) <= value <= max(target, second_target)
        elif op == "in":
            return value in target if isinstance(target, (list, tuple, set)) else False
        elif op == "not in":
            return value not in target if isinstance(target, (list, tuple, set)) else True

        return False


class CompositeFactor(Factor):
    """组合因子

    支持多个因子的组合计算。
    """

    name = "composite"
    category = "composite"

    def __init__(self, factors: List[Factor], weights: Optional[List[float]] = None):
        """初始化组合因子

        Args:
            factors: 因子列表
            weights: 权重列表，如果为 None 则平均权重
        """
        super().__init__()
        self.factors = factors
        self.weights = weights or [1.0 / len(factors)] * len(factors)

    def calculate(self, symbol: str) -> float:
        """计算加权因子值

        Args:
            symbol: 股票代码

        Returns:
            加权因子值
        """
        total = 0.0
        for factor, weight in zip(self.factors, self.weights):
            try:
                value = factor.get_value(symbol)
                if value is not None:
                    total += float(value) * weight
            except (TypeError, ValueError):
                continue
        return total

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件

        Args:
            value: 因子值
            condition: 条件字典

        Returns:
            是否满足条件
        """
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 0))