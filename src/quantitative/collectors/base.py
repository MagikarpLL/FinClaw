"""数据采集器基类"""
from abc import ABC, abstractmethod
from typing import Optional
import pandas as pd


class BaseCollector(ABC):
    """数据采集器基类"""

    @abstractmethod
    def fetch_daily(self, code: str, days: int = 250) -> Optional[pd.DataFrame]:
        """
        获取日线数据

        Args:
            code: 股票代码
            days: 获取天数

        Returns:
            DataFrame with columns: trade_date, open, high, low, close, volume, adjusted_close
        """
        pass

    @abstractmethod
    def fetch_realtime(self, codes: list[str]) -> Optional[pd.DataFrame]:
        """
        批量获取实时行情

        Args:
            codes: 股票代码列表

        Returns:
            DataFrame with realtime quotes
        """
        pass

    @abstractmethod
    def get_stock_info(self, code: str) -> Optional[dict]:
        """
        获取股票基本信息

        Args:
            code: 股票代码

        Returns:
            dict with stock info (name, industry, exchange)
        """
        pass
