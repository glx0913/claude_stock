"""量化选股系统

基于基本面、资金流、技术面的多维度量化选股系统。

模块:
    - Selector: 选股引擎
    - factors: 因子定义模块
        - fundamental: 基本面因子 (PE, PB, ROE, 毛利率, 净利率, 营收增长率)
        - fund_flow: 资金流因子 (主力净流入, 超大单净流入, 大单净流入)
        - technical: 技术面因子 (涨跌幅, 换手率, 波动率, MA均线偏离)
    - storage: 数据存储

使用示例:
    >>> from selector import Selector
    >>> from selector.factors import PE, ROE, MainFlow, Turnover
    >>>
    >>> selector = Selector()
    >>> selector.add_factor(PE(), {"op": "<", "value": 20})
    >>> selector.add_factor(ROE(), {"op": ">", "value": 10})
    >>> selector.add_factor(MainFlow(), {"op": ">", "value": 0})
    >>> selector.add_factor(Turnover(), {"op": ">=", "value": 5})
    >>>
    >>> results = selector.scan()
    >>> for stock in results:
    ...     print(f"{stock['code']} {stock['name']} 得分: {stock['score']}")
"""

from .engine import Selector, FilterType
from .storage import Storage

__all__ = [
    "Selector",
    "FilterType",
    "Storage",
]