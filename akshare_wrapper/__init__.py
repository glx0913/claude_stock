"""AKShare 量化接口封装

专注于行情+财务+资金流模块，便于量化应用使用。

模块:
    - Market: 市场行情接口
    - History: 历史数据接口
    - Financial: 财务数据接口
    - FundFlow: 资金流接口
    - LHB: 龙虎榜接口
    - Stock: 个股信息接口

使用示例:
    >>> from akshare_wrapper import Market, Financial, FundFlow
    >>>
    >>> # 实时行情
    >>> market = Market()
    >>> df = market.get_spot()
    >>>
    >>> # 历史K线
    >>> df = market.get_kline("000001", "daily", "20240101", "20250306")
    >>>
    >>> # 财务报表
    >>> financial = Financial()
    >>> df = financial.get_balance_sheet("000001")
    >>>
    >>> # 资金流向
    >>> fund_flow = FundFlow()
    >>> df = fund_flow.get_individual("000001")
"""
from .base import AKShareBase, Cache, RetryError
from .market import Market
from .history import History
from .financial import Financial
from .fund_flow import FundFlow
from .lhb import LHB
from .stock import Stock

__all__ = [
    "AKShareBase",
    "Cache",
    "RetryError",
    "Market",
    "History",
    "Financial",
    "FundFlow",
    "LHB",
    "Stock",
]

__version__ = "0.1.0"