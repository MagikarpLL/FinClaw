"""MACD因子"""
from typing import Optional
import pandas as pd

try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False

from .base import BaseFactor


class MACDFactor(BaseFactor):
    """MACD因子 (DIF, DEA, MACD柱状图)"""

    def __init__(self, fast: int = 12, slow: int = 26, signal: int = 9):
        super().__init__("MACD")
        self.fast = fast
        self.slow = slow
        self.signal = signal

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算MACD因子

        添加列: dif, dea, macd_hist
        """
        close = df['adjusted_close'].values

        if TALIB_AVAILABLE:
            dif, dea, hist = talib.MACD(close, fastperiod=self.fast, slowperiod=self.slow, signalperiod=self.signal)
        else:
            # 备用实现
            import pandas as pd
            ema_fast = pd.Series(close).ewm(span=self.fast).mean()
            ema_slow = pd.Series(close).ewm(span=self.slow).mean()
            dif = ema_fast - ema_slow
            dea = dif.ewm(span=self.signal).mean()
            hist = (dif - dea) * 2

        df['dif'] = dif
        df['dea'] = dea
        df['macd_hist'] = hist

        return df

    def generate_signal(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        生成MACD信号

        信号类型:
        - macd_golden: 金叉（DIF上穿DEA）
        - macd_dead: 死叉（DIF下穿DEA）
        - macd_divergence: 底背离
        """
        if 'dif' not in df.columns or 'dea' not in df.columns:
            return df

        df = self.calculate(df)

        # 金叉/死叉信号
        df['macd_golden'] = 0
        df['macd_dead'] = 0

        # 金叉：当前DIF > DEA 且 前一天DIF <= DEA
        golden = (df['dif'] > df['dea']) & (df['dif'].shift(1) <= df['dea'].shift(1))
        df.loc[golden, 'macd_golden'] = 1

        # 死叉：当前DIF < DEA 且 前一天DIF >= DEA
        dead = (df['dif'] < df['dea']) & (df['dif'].shift(1) >= df['dea'].shift(1))
        df.loc[dead, 'macd_dead'] = 1

        return df

    def calculate_strength(self, row: pd.Series) -> float:
        """
        计算MACD信号强度 (0.0 - 1.0)

        基于MACD柱状图强度
        """
        hist = row.get('macd_hist', 0)
        if hist == 0:
            return 0.0

        # 柱状图绝对值越大，信号越强
        # 归一化到 0-1
        strength = min(1.0, abs(hist) / 0.5)  # 0.5视为强信号

        return strength
