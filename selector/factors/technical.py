"""技术面因子

提供涨跌幅、换手率、波动率、MA均线偏离等技术面因子。
"""
from typing import Any, Optional, List
import pandas as pd

from akshare_wrapper import Market
from .base import Factor


class MarketData:
    """市场数据单例

    统一管理市场数据获取，避免重复请求。
    """
    _instance: Optional['MarketData'] = None
    _market: Optional[Market] = None
    _spot_cache: Optional[pd.DataFrame] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._market = Market()
        return cls._instance

    def get_spot(self, use_cache: bool = True) -> pd.DataFrame:
        """获取实时行情"""
        if use_cache and self._spot_cache is not None:
            return self._spot_cache
        self._spot_cache = self._market.get_spot(use_cache=False)
        return self._spot_cache

    def get_daily(self, symbol: str, days: int = 20) -> pd.DataFrame:
        """获取历史日线"""
        from datetime import datetime, timedelta
        end_date = datetime.now().strftime("%Y%m%d")
        start_date = (datetime.now() - timedelta(days=days * 2)).strftime("%Y%m%d")
        return self._market.get_daily(symbol, start_date, end_date, adjust="")


class PriceChange(Factor):
    """涨跌幅因子

    涨跌幅 = (当前价格 - 昨日收盘价) / 昨日收盘价 * 100%
    """
    name = "price_change"
    category = "technical"

    def __init__(self):
        super().__init__()
        self._data = MarketData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算涨跌幅

        Args:
            symbol: 股票代码

        Returns:
            涨跌幅（百分比），如果无法计算则返回 None
        """
        try:
            df = self._data.get_spot()
            if df is None or df.empty:
                return None

            # 查找股票
            code_col = None
            for col in df.columns:
                if '代码' in col:
                    code_col = col
                    break

            if code_col is None:
                return None

            stock = df[df[code_col] == symbol]
            if stock.empty:
                return None

            # 获取涨跌幅列
            for col in df.columns:
                if '涨跌幅' in col:
                    value = stock.iloc[0][col]
                    return float(value) if pd.notna(value) else None

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 0))


class Turnover(Factor):
    """换手率因子

    换手率 = 成交股数 / 流通股本 * 100%
    较高的换手率表示股票交易活跃。
    """
    name = "turnover"
    category = "technical"

    def __init__(self):
        super().__init__()
        self._data = MarketData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算换手率

        Args:
            symbol: 股票代码

        Returns:
            换手率（百分比），如果无法计算则返回 None
        """
        try:
            df = self._data.get_spot()
            if df is None or df.empty:
                return None

            # 查找股票
            code_col = None
            for col in df.columns:
                if '代码' in col:
                    code_col = col
                    break

            if code_col is None:
                return None

            stock = df[df[code_col] == symbol]
            if stock.empty:
                return None

            # 获取换手率列
            for col in df.columns:
                if '换手率' in col:
                    value = stock.iloc[0][col]
                    return float(value) if pd.notna(value) else None

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件

        默认条件：换手率 >= 5%
        """
        return self.compare(value, condition.get("op", ">="),
                           condition.get("value", 5))


class Volatility(Factor):
    """波动率因子

    波动率 = N日内最高价与最低价之差 / N日前收盘价 * 100%
    较高的波动率表示股票价格波动较大。
    """
    name = "volatility"
    category = "technical"

    def __init__(self, days: int = 20):
        """初始化波动率因子

        Args:
            days: 计算周期，默认 20 天
        """
        super().__init__()
        self.days = days
        self._data = MarketData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算波动率

        Args:
            symbol: 股票代码

        Returns:
            波动率（百分比），如果无法计算则返回 None
        """
        try:
            df = self._data.get_daily(symbol, self.days)
            if df is None or df.empty or len(df) < self.days:
                return None

            # 获取收盘价列
            close_col = None
            high_col = None
            low_col = None

            for col in df.columns:
                col_lower = col.lower()
                if '收盘' in col or close_col is None and 'close' in col_lower:
                    close_col = col
                if '最高' in col or high_col is None and 'high' in col_lower:
                    high_col = col
                if '最低' in col or low_col is None and 'low' in col_lower:
                    low_col = col

            if close_col is None or high_col is None or low_col is None:
                return None

            # 计算波动率
            recent = df.tail(self.days)
            max_high = recent[high_col].max()
            min_low = recent[low_col].min()
            base_price = df.iloc[-self.days][close_col]

            if pd.notna(max_high) and pd.notna(min_low) and pd.notna(base_price) and base_price > 0:
                return float((max_high - min_low) / base_price * 100)

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", "<"),
                           condition.get("value", 10))


class MADeviation(Factor):
    """MA均线偏离因子

    偏离度 = (当前价格 - N日均价) / N日均价 * 100%
    正值表示价格高于均线，负值表示价格低于均线。
    """
    name = "ma_deviation"
    category = "technical"

    def __init__(self, days: int = 20):
        """初始化 MA 偏离因子

        Args:
            days: 均线周期，默认 20 日
        """
        super().__init__()
        self.days = days
        self._data = MarketData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算 MA 偏离度

        Args:
            symbol: 股票代码

        Returns:
            偏离度（百分比），如果无法计算则返回 None
        """
        try:
            df = self._data.get_daily(symbol, self.days)
            if df is None or df.empty or len(df) < self.days:
                return None

            # 获取收盘价列
            close_col = None
            for col in df.columns:
                col_lower = col.lower()
                if '收盘' in col or close_col is None and 'close' in col_lower:
                    close_col = col

            if close_col is None:
                return None

            # 计算 N 日均线
            ma = df[close_col].tail(self.days).mean()
            current_price = df.iloc[-1][close_col]

            if pd.notna(ma) and pd.notna(current_price) and ma > 0:
                return float((current_price - ma) / ma * 100)

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件

        默认条件：偏离度在 -5% 到 5% 之间（股价接近均线）
        """
        op = condition.get("op", "between")
        if op == "between":
            return self.compare(
                value, "between",
                condition.get("value", -5),
                condition.get("second_value", 5)
            )
        return self.compare(value, op, condition.get("value", 0))


class VolumeRatio(Factor):
    """量比因子

    量比 = 当前成交量 / 过去5日平均成交量
    大于 1 表示当前成交量高于平均水平。
    """
    name = "volume_ratio"
    category = "technical"

    def __init__(self):
        super().__init__()
        self._data = MarketData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算量比

        Args:
            symbol: 股票代码

        Returns:
            量比，如果无法计算则返回 None
        """
        try:
            df = self._data.get_spot()
            if df is None or df.empty:
                return None

            # 查找股票
            code_col = None
            for col in df.columns:
                if '代码' in col:
                    code_col = col
                    break

            if code_col is None:
                return None

            stock = df[df[code_col] == symbol]
            if stock.empty:
                return None

            # 获取量比列
            for col in df.columns:
                if '量比' in col:
                    value = stock.iloc[0][col]
                    return float(value) if pd.notna(value) else None

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", ">"),
                           condition.get("value", 1))


class Amplitude(Factor):
    """振幅因子

    振幅 = (最高价 - 最低价) / 昨日收盘价 * 100%
    较高的振幅表示股票价格波动较大。
    """
    name = "amplitude"
    category = "technical"

    def __init__(self):
        super().__init__()
        self._data = MarketData()

    def calculate(self, symbol: str) -> Optional[float]:
        """计算振幅

        Args:
            symbol: 股票代码

        Returns:
            振幅（百分比），如果无法计算则返回 None
        """
        try:
            df = self._data.get_spot()
            if df is None or df.empty:
                return None

            # 查找股票
            code_col = None
            for col in df.columns:
                if '代码' in col:
                    code_col = col
                    break

            if code_col is None:
                return None

            stock = df[df[code_col] == symbol]
            if stock.empty:
                return None

            # 获取振幅列
            for col in df.columns:
                if '振幅' in col:
                    value = stock.iloc[0][col]
                    return float(value) if pd.notna(value) else None

            return None
        except Exception:
            return None

    def meet_criteria(self, value: Any, condition: dict) -> bool:
        """判断是否满足条件"""
        return self.compare(value, condition.get("op", "<"),
                           condition.get("value", 10))