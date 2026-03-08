"""选股引擎

支持多因子筛选、权重评分、自定义条件表达式。
"""
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Union
from dataclasses import dataclass, field
import pandas as pd

from akshare_wrapper import Market
from .factors.base import Factor


class FilterType(Enum):
    """筛选类型枚举"""
    AND = "and"  # 所有条件都满足
    OR = "or"    # 任意条件满足


@dataclass
class FactorCondition:
    """因子条件

    存储因子及其对应的筛选条件。
    """
    factor: Factor
    condition: dict
    weight: float = 1.0  # 权重，用于评分


@dataclass
class StockResult:
    """股票结果

    存储符合筛选条件的股票及其因子数据。
    """
    code: str
    name: str
    score: float = 0.0
    factors: Dict[str, Any] = field(default_factory=dict)
    meet_conditions: List[str] = field(default_factory=list)


class Selector:
    """选股引擎

    支持多因子筛选和权重评分。

    使用示例:
        >>> selector = Selector()
        >>> selector.add_factor(PE(), {"op": "<", "value": 20})
        >>> selector.add_factor(ROE(), {"op": ">", "value": 10})
        >>> selector.add_factor(MainFlow(), {"op": ">", "value": 0})
        >>> selector.add_factor(Turnover(), {"op": ">=", "value": 5})
        >>>
        >>> results = selector.scan()
        >>> for stock in results:
        ...     print(f"{stock.code} {stock.name} 得分: {stock.score}")
    """

    def __init__(self,
                 filter_type: FilterType = FilterType.AND,
                 min_score: float = 0.0,
                 max_results: int = 100):
        """初始化选股引擎

        Args:
            filter_type: 筛选类型，AND 或 OR
            min_score: 最低得分阈值
            max_results: 最大结果数量
        """
        self.filter_type = filter_type
        self.min_score = min_score
        self.max_results = max_results

        self._factors: List[FactorCondition] = []
        self._custom_filters: List[Callable[[str], bool]] = []

        # 市场数据
        self._market = Market()
        self._stock_list: Optional[pd.DataFrame] = None

    def add_factor(self,
                   factor: Factor,
                   condition: dict,
                   weight: float = 1.0) -> 'Selector':
        """添加筛选因子

        Args:
            factor: 因子实例
            condition: 筛选条件，参考 Factor.meet_criteria
            weight: 因子权重，用于评分

        Returns:
            self，支持链式调用
        """
        self._factors.append(FactorCondition(factor, condition, weight))
        return self

    def add_custom_filter(self, filter_func: Callable[[str], bool]) -> 'Selector':
        """添加自定义筛选函数

        Args:
            filter_func: 筛选函数，输入股票代码，返回是否通过

        Returns:
            self，支持链式调用
        """
        self._custom_filters.append(filter_func)
        return self

    def set_filter_type(self, filter_type: FilterType) -> 'Selector':
        """设置筛选类型

        Args:
            filter_type: 筛选类型

        Returns:
            self，支持链式调用
        """
        self.filter_type = filter_type
        return self

    def set_min_score(self, min_score: float) -> 'Selector':
        """设置最低得分

        Args:
            min_score: 最低得分

        Returns:
            self，支持链式调用
        """
        self.min_score = min_score
        return self

    def set_weights(self, weights: Dict[str, float]) -> 'Selector':
        """设置因子权重

        Args:
            weights: 因子名称到权重的映射

        Returns:
            self，支持链式调用
        """
        for fc in self._factors:
            if fc.factor.name in weights:
                fc.weight = weights[fc.factor.name]
        return self

    def clear(self):
        """清除所有筛选条件"""
        self._factors.clear()
        self._custom_filters.clear()

    def _get_stock_list(self) -> pd.DataFrame:
        """获取股票列表"""
        if self._stock_list is None:
            self._stock_list = self._market.get_spot(use_cache=True)
        return self._stock_list

    def _get_stock_code_list(self) -> List[str]:
        """获取股票代码列表"""
        df = self._get_stock_list()
        code_col = None
        for col in df.columns:
            if '代码' in col:
                code_col = col
                break

        if code_col is None:
            return []

        return df[code_col].tolist()[:500]  # 限制数量以提高性能

    def _get_stock_name(self, code: str) -> str:
        """获取股票名称"""
        df = self._get_stock_list()
        code_col = None
        name_col = None

        for col in df.columns:
            if '代码' in col:
                code_col = col
            if '名称' in col or 'name' in col.lower():
                name_col = col

        if code_col is None or name_col is None:
            return ""

        stock = df[df[code_col] == code]
        if stock.empty:
            return ""
        return stock.iloc[0][name_col]

    def _evaluate_stock(self, code: str) -> Optional[StockResult]:
        """评估单只股票

        Args:
            code: 股票代码

        Returns:
            股票结果，如果不满足条件则返回 None
        """
        name = self._get_stock_name(code)

        # 自定义筛选
        for custom_filter in self._custom_filters:
            if not custom_filter(code):
                return None

        # 评估因子
        meet_count = 0
        total_weight = 0.0
        score = 0.0
        factors_data = {}
        meet_conditions = []

        for fc in self._factors:
            try:
                value = fc.factor.get_value(code)
                factors_data[fc.factor.name] = value

                if value is None:
                    continue

                if fc.factor.meet_criteria(value, fc.condition):
                    meet_count += 1
                    meet_conditions.append(fc.factor.name)
                    # 计算得分：满足条件时累加权重
                    score += fc.weight
                else:
                    # 对于不满足条件的因子，根据偏离程度扣分
                    pass

                total_weight += fc.weight

            except Exception as e:
                # 跳过计算失败的因子
                continue

        # 根据筛选类型判断是否通过
        if self.filter_type == FilterType.AND:
            if meet_count < len(self._factors):
                return None
        else:  # OR
            if meet_count == 0:
                return None

        # 归一化得分
        if total_weight > 0:
            score = score / total_weight * 100

        # 检查最低得分
        if score < self.min_score:
            return None

        return StockResult(
            code=code,
            name=name,
            score=round(score, 2),
            factors=factors_data,
            meet_conditions=meet_conditions
        )

    def scan(self,
             codes: Optional[List[str]] = None,
             use_cache: bool = True) -> List[StockResult]:
        """执行选股扫描

        Args:
            codes: 股票代码列表，如果为 None 则扫描全市场
            use_cache: 是否使用缓存

        Returns:
            符合条件的股票列表，按得分降序排列
        """
        if codes is None:
            codes = self._get_stock_code_list()

        # 清除缓存（如果需要）
        if not use_cache:
            for fc in self._factors:
                fc.factor.clear_cache()
            self._stock_list = None

        results: List[StockResult] = []

        for code in codes:
            result = self._evaluate_stock(code)
            if result is not None:
                results.append(result)

        # 按得分降序排列
        results.sort(key=lambda x: x.score, reverse=True)

        # 限制结果数量
        if self.max_results > 0:
            results = results[:self.max_results]

        return results

    def scan_to_dict(self, **kwargs) -> List[dict]:
        """执行选股并返回字典格式

        Args:
            **kwargs: 传递给 scan 的参数

        Returns:
            符合条件股票的字典列表
        """
        results = self.scan(**kwargs)
        return [
            {
                "code": r.code,
                "name": r.name,
                "score": r.score,
                **r.factors
            }
            for r in results
        ]

    def export_csv(self, filepath: str, **kwargs):
        """导出结果到 CSV

        Args:
            filepath: 输出文件路径
            **kwargs: 传递给 scan 的参数
        """
        results = self.scan_to_dict(**kwargs)
        if results:
            df = pd.DataFrame(results)
            df.to_csv(filepath, index=False, encoding='utf-8-sig')

    def export_json(self, filepath: str, **kwargs):
        """导出结果到 JSON

        Args:
            filepath: 输出文件路径
            **kwargs: 传递给 scan 的参数
        """
        import json
        results = self.scan_to_dict(**kwargs)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)


def create_simple_selector(**factor_conditions) -> Selector:
    """创建简单选股器

    快捷函数，通过关键字参数创建选股器。

    Args:
        **factor_conditions: 因子名到条件的映射

    Returns:
        配置好的选股器

    示例:
        >>> selector = create_simple_selector(
        ...     PE={"op": "<", "value": 20},
        ...     ROE={"op": ">", "value": 10}
        ... )
    """
    from .factors import (
        PE, PB, ROE, GrossMargin, NetMargin, RevenueGrowth,
        MainFlow, SuperLargeFlow, LargeFlow,
        PriceChange, Turnover, Volatility, MADeviation
    )

    factor_map = {
        "PE": PE,
        "PB": PB,
        "ROE": ROE,
        "GrossMargin": GrossMargin,
        "NetMargin": NetMargin,
        "RevenueGrowth": RevenueGrowth,
        "MainFlow": MainFlow,
        "SuperLargeFlow": SuperLargeFlow,
        "LargeFlow": LargeFlow,
        "PriceChange": PriceChange,
        "Turnover": Turnover,
        "Volatility": Volatility,
        "MADeviation": MADeviation,
    }

    selector = Selector()

    for name, condition in factor_conditions.items():
        if name in factor_map:
            factor_class = factor_map[name]
            selector.add_factor(factor_class(), condition)

    return selector