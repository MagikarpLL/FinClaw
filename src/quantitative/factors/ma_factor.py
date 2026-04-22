"""均线因子"""
from typing import Optional
import pandas as pd

try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False
    # 简单实现备用
    def talib_MA(close, timeperiod):
        import pandas as pd
        return pd.Series(close).rolling(window=timeperiod).mean().values

from .base import BaseFactor


class MAFactor(BaseFactor):
    """均线因子 (MA5, MA10, MA20, MA60)"""

    def __init__(self, periods: tuple = (5, 10, 20, 60)):
        super().__init__("MA")
        self.periods = periods

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算均线因子

        添加列: ma5, ma10, ma20, ma60
        """
        close = df['adjusted_close'].values

        if TALIB_AVAILABLE:
            for period in self.periods:
                col_name = f'ma{period}'
                if col_name not in df.columns or df[col_name].isna().all():
                    df[col_name] = talib.MA(close, timeperiod=period)
        else:
            # 备用：使用pandas计算
            for period in self.periods:
                col_name = f'ma{period}'
                if col_name not in df.columns or df[col_name].isna().all():
                    df[col_name] = pd.Series(close).rolling(window=period).mean().values

        return df

    def generate_signal(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        生成均线信号

        信号类型:
        - ma_golden_cross: 金叉（短期上穿长期）
        - ma_dead_cross: 死叉（短期下穿长期）
        - ma多头排列: 多头排列（短>中>长）
        - ma空头排列: 空头排列（短<中<长）
        """
        if 'ma5' not in df.columns or 'ma20' not in df.columns:
            return df

        df = self.calculate(df)

        # 金叉/死叉信号（MA5上穿/下穿MA20）
        df['ma_golden_cross'] = 0
        df['ma_dead_cross'] = 0

        # 金叉：当前MA5 > MA20 且 前一天MA5 <= MA20
        golden = (df['ma5'] > df['ma20']) & (df['ma5'].shift(1) <= df['ma20'].shift(1))
        df.loc[golden, 'ma_golden_cross'] = 1

        # 死叉：当前MA5 < MA20 且 前一天MA5 >= MA20
        dead = (df['ma5'] < df['ma20']) & (df['ma5'].shift(1) >= df['ma20'].shift(1))
        df.loc[dead, 'ma_dead_cross'] = 1

        # 多头/空头排列
        df['ma_bullish'] = 0
        df['ma_bearish'] = 0

        # 多头排列：MA5 > MA10 > MA20 > MA60
        bullish = (df['ma5'] > df['ma10']) & (df['ma10'] > df['ma20']) & (df['ma20'] > df['ma60'])
        df.loc[bullish, 'ma_bullish'] = 1

        # 空头排列：MA5 < MA10 < MA20 < MA60
        bearish = (df['ma5'] < df['ma10']) & (df['ma10'] < df['ma20']) & (df['ma20'] < df['ma60'])
        df.loc[bearish, 'ma_bearish'] = 1

        return df

    def calculate_strength(self, row: pd.Series) -> float:
        """
        计算信号强度 (0.0 - 1.0)

        基于均线偏离度计算强度
        """
        if 'ma5' not in row or 'ma20' not in row:
            return 0.0

        ma5 = row.get('ma5', 0)
        ma20 = row.get('ma20', 0)

        if ma20 == 0:
            return 0.0

        # 计算偏离度
        deviation = abs(ma5 - ma20) / ma20

        # 5%偏离度 = 1.0 强度
        return min(1.0, deviation / 0.05)
