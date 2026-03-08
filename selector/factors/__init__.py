"""因子定义模块

提供各类因子的实现：
- 基本面因子：PE、PB、ROE、毛利率、净利率、营收增长率
- 资金流因子：主力净流入、超大单净流入、大单净流入
- 技术面因子：涨跌幅、换手率、波动率、MA均线偏离
"""

from .base import Factor
from .fundamental import PE, PB, ROE, GrossMargin, NetMargin, RevenueGrowth
from .fund_flow import MainFlow, SuperLargeFlow, LargeFlow
from .technical import PriceChange, Turnover, Volatility, MADeviation

__all__ = [
    "Factor",
    # 基本面因子
    "PE",
    "PB",
    "ROE",
    "GrossMargin",
    "NetMargin",
    "RevenueGrowth",
    # 资金流因子
    "MainFlow",
    "SuperLargeFlow",
    "LargeFlow",
    # 技术面因子
    "PriceChange",
    "Turnover",
    "Volatility",
    "MADeviation",
]