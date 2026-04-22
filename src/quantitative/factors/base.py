"""因子基类"""
from abc import ABC, abstractmethod
from typing import Optional
import pandas as pd


class BaseFactor(ABC):
    """因子计算基类"""

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        计算因子值

        Args:
            df: 包含至少 'adjusted_close' 和 'volume' 列的DataFrame

        Returns:
            添加了因子列的DataFrame
        """
        pass

    def get_required_columns(self) -> list[str]:
        """获取需要的列"""
        return ['adjusted_close']

    def validate_data(self, df: pd.DataFrame) -> bool:
        """验证数据完整性"""
        for col in self.get_required_columns():
            if col not in df.columns:
                return False
            if df[col].isna().all():
                return False
        return True
