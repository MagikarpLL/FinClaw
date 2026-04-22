"""成交量因子"""
from typing import Optional
import pandas as pd

from .base import BaseFactor


class VolumeFactor(BaseFactor):
    """成交量因子"""

    def __init__(self, period: int = 20, surge_threshold: float = 1.5):
        super().__init__("VOLUME")
        self.period = period
        self.surge_threshold = surge_threshold  # 放量倍数阈值

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算成交量因子

        添加列: volume_ma, volume_ratio, volume_surge
        """
        if 'volume' not in df.columns:
            return df

        # 计算成交量均线
        df['volume_ma'] = df['volume'].rolling(window=self.period).mean()

        # 计算量比（今日成交量/成交量均线）
        df['volume_ratio'] = df['volume'] / df['volume_ma']

        return df

    def generate_signal(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        生成成交量信号

        信号类型:
        - volume_surge: 放量（量比 > 1.5）
        - volume_shrink: 缩量（量比 < 0.5）
        - volume_normal: 正常
        """
        if 'volume_ratio' not in df.columns:
            return df

        df = self.calculate(df)

        df['volume_signal'] = 0  # 0=正常, 1=放量, -1=缩量

        df.loc[df['volume_ratio'] > self.surge_threshold, 'volume_signal'] = 1
        df.loc[df['volume_ratio'] < 0.5, 'volume_signal'] = -1

        return df

    def calculate_strength(self, row: pd.Series) -> float:
        """
        计算成交量信号强度 (0.0 - 1.0)

        基于量比计算
        """
        ratio = row.get('volume_ratio', 1.0)

        if ratio >= self.surge_threshold:
            # 放量：量比越大，信号越强
            return min(1.0, (ratio - 1) / 2 + 0.5)
        elif ratio <= 0.5:
            # 缩量：量比越小，强度适中
            return min(0.5, (0.5 - ratio) / 0.5 * 0.3)
        else:
            return 0.2  # 正常量
