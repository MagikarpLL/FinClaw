"""RSI因子"""
from typing import Optional
import pandas as pd

try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False

from .base import BaseFactor


class RSIFactor(BaseFactor):
    """RSI因子 (RSI14)"""

    def __init__(self, period: int = 14):
        super().__init__("RSI")
        self.period = period

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算RSI因子

        添加列: rsi14
        """
        close = df['adjusted_close'].values

        if TALIB_AVAILABLE:
            df['rsi14'] = talib.RSI(close, timeperiod=self.period)
        else:
            # 备用实现
            import pandas as pd
            delta = pd.Series(close).diff()
            gain = delta.where(delta > 0, 0).rolling(window=self.period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=self.period).mean()
            rs = gain / loss
            df['rsi14'] = 100 - (100 / (1 + rs))

        return df

    def generate_signal(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        生成RSI信号

        信号类型:
        - rsi_overbought: RSI > 70 超买
        - rsi_oversold: RSI < 30 超卖
        - rsi_neutral: RSI 50 中性
        """
        if 'rsi14' not in df.columns:
            return df

        df = self.calculate(df)

        df['rsi_signal'] = 0  # 0=中性, 1=超买, -1=超卖

        df.loc[df['rsi14'] > 70, 'rsi_signal'] = 1   # 超买
        df.loc[df['rsi14'] < 30, 'rsi_signal'] = -1  # 超卖

        return df

    def calculate_strength(self, row: pd.Series) -> float:
        """
        计算RSI信号强度 (0.0 - 1.0)

        RSI远离50的程度，越远信号越强
        """
        rsi = row.get('rsi14', 50)

        # 计算距离50的程度（50为中性点）
        distance = abs(rsi - 50) / 50

        # RSI=30或70时，距离为 20/50 = 0.4
        # RSI=20或80时，距离为 30/50 = 0.6
        return min(1.0, distance * 1.5)  # 放大到0-1范围
