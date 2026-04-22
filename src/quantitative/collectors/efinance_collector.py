"""东方财富数据采集器"""
from typing import Optional
import pandas as pd

try:
    import efinance as ef
    EFINANCE_AVAILABLE = True
except ImportError:
    EFINANCE_AVAILABLE = False

from .base import BaseCollector


class EFinanceCollector(BaseCollector):
    """东方财富数据采集器"""

    def __init__(self):
        self.available = EFINANCE_AVAILABLE

    def fetch_daily(self, code: str, days: int = 250) -> Optional[pd.DataFrame]:
        """
        获取日线数据（前复权）

        Returns DataFrame with columns:
        trade_date, open, high, low, close, volume, adjusted_close
        """
        if not self.available:
            return None

        try:
            # efinance获取股票历史行情
            df = ef.stock.get_quote_history(code)

            if df is None or df.empty:
                return None

            # 标准化列名
            df = df.rename(columns={
                '日期': 'trade_date',
                '股票代码': 'code',
                '开盘': 'open',
                '收盘': 'close',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'turnover',
                '振幅': 'amplitude',
                '涨跌幅': 'pct_change',
                '涨跌额': 'price_change',
                '换手率': 'turnover_rate',
            })

            # 获取前复权数据
            if '复权收盘' in df.columns:
                df['adjusted_close'] = df['复权收盘']
            elif '收盘' in df.columns:
                df['adjusted_close'] = df['close']
            else:
                return None

            # 转换日期格式
            df['trade_date'] = pd.to_datetime(df['trade_date']).dt.date

            # 只保留需要的列
            df = df[['trade_date', 'open', 'high', 'low', 'close', 'volume', 'adjusted_close']]

            # 按日期排序
            df = df.sort_values('trade_date').tail(days)

            # 重置索引
            df = df.reset_index(drop=True)

            return df

        except Exception as e:
            print(f"Failed to fetch daily data for {code}: {e}")
            return None

    def fetch_realtime(self, codes: list[str]) -> Optional[pd.DataFrame]:
        """
        批量获取实时行情
        """
        if not self.available:
            return None

        try:
            df = ef.stock.get_realtime_quotes(codes)

            if df is None or df.empty:
                return None

            return df

        except Exception as e:
            print(f"Failed to fetch realtime quotes: {e}")
            return None

    def get_stock_info(self, code: str) -> Optional[dict]:
        """
        获取股票基本信息（名称、行业、交易所）
        """
        if not self.available:
            return None

        try:
            # 获取基本信息
            info = ef.stock.get_profile(code)

            if info is None or info.empty:
                return None

            return {
                'code': code,
                'name': info.iloc[0].get('股票名称', ''),
                'industry': info.iloc[0].get('行业', ''),
                'exchange': 'SH' if code.startswith('6') else 'SZ',
            }

        except Exception as e:
            print(f"Failed to get stock info for {code}: {e}")
            return None

    def fetch_industry(self, code: str) -> Optional[str]:
        """获取所属行业"""
        if not self.available:
            return None

        try:
            df = ef.stock.get_belong_industry(code)

            if df is not None and not df.empty:
                return df.iloc[0].get('板块名称', '')
            return None

        except Exception:
            return None
