"""布林带因子"""
from typing import Optional
import pandas as pd

try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False

from .base import BaseFactor


class BollFactor(BaseFactor):
    """布林带因子"""

    def __init__(self, period: int = 20, nbdevup: float = 2.0, nbdevdn: float = 2.0):
        super().__init__("BOLL")
        self.period = period
        self.nbdevup = nbdevup
        self.nbdevdn = nbdevdn

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算布林带因子

        添加列: boll_upper, boll_middle, boll_lower
        """
        close = df['adjusted_close'].values

        if TALIB_AVAILABLE:
            upper, middle, lower = talib.BBANDS(
                close,
                timeperiod=self.period,
                nbdevup=self.nbdevup,
                nbdevdn=self.nbdevdn
            )
        else:
            # 备用实现
            import pandas as pd
            middle = pd.Series(close).rolling(window=self.period).mean()
            std = pd.Series(close).rolling(window=self.period).std()
            upper = middle + std * self.nbdevup
            lower = middle - std * self.nbdevdn

        df['boll_upper'] = upper
        df['boll_middle'] = middle
        df['boll_lower'] = lower

        return df

    def generate_signal(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        生成布林带信号

        信号类型:
        - boll_upper_break: 突破上轨
        - boll_lower_break: 跌破下轨
        - boll_regression: 回归中轨
        """
        if 'boll_upper' not in df.columns:
            return df

        df = self.calculate(df)

        price = df['adjusted_close']

        # 突破上轨
        df['boll_upper_break'] = 0
        break_up = (price > df['boll_upper']) & (price.shift(1) <= df['boll_upper'].shift(1))
        df.loc[break_up, 'boll_upper_break'] = 1

        # 跌破下轨
        df['boll_lower_break'] = 0
        break_down = (price < df['boll_lower']) & (price.shift(1) >= df['boll_lower'].shift(1))
        df.loc[break_down, 'boll_lower_break'] = 1

        return df

    def calculate_strength(self, row: pd.Series) -> float:
        """
        计算布林带信号强度 (0.0 - 1.0)

        基于价格偏离布林带中轨的程度
        """
        price = row.get('adjusted_close', 0)
        middle = row.get('boll_middle', 0)
        upper = row.get('boll_upper', 0)
        lower = row.get('boll_lower', 0)

        if middle == 0 or upper == lower:
            return 0.0

        # 价格偏离中轨的程度
        deviation = abs(price - middle) / (upper - lower)

        return min(1.0, deviation)
