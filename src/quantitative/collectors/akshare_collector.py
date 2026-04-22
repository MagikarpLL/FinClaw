"""AKShare数据采集器（备用）"""
from typing import Optional
import pandas as pd

try:
    import akshare as ak
    AKSHARE_AVAILABLE = True
except ImportError:
    AKSHARE_AVAILABLE = False

from .base import BaseCollector


class AKShareCollector(BaseCollector):
    """AKShare数据采集器（备用数据源）"""

    def __init__(self):
        self.available = AKSHARE_AVAILABLE

    def fetch_daily(self, code: str, days: int = 250) -> Optional[pd.DataFrame]:
        """
        获取日线数据

        Returns DataFrame with columns:
        trade_date, open, high, low, close, volume, adjusted_close
        """
        if not self.available:
            return None

        try:
            # 判断交易所
            if code.startswith('6'):
                symbol = f"sh{code}"
            else:
                symbol = f"sz{code}"

            # 使用日线行情接口
            df = ak.stock_zh_a_hist(symbol=symbol, period="daily", adjust="qfq")

            if df is None or df.empty:
                return None

            # 标准化列名
            df = df.rename(columns={
                '日期': 'trade_date',
                '开盘': 'open',
                '收盘': 'close',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'turnover',
                '涨跌幅': 'pct_change',
                '换手率': 'turnover_rate',
            })

            df['adjusted_close'] = df['close']  # 前复权

            # 转换日期格式
            df['trade_date'] = pd.to_datetime(df['trade_date']).dt.date

            # 只保留需要的列
            df = df[['trade_date', 'open', 'high', 'low', 'close', 'volume', 'adjusted_close']]

            # 按日期排序并取最近N天
            df = df.sort_values('trade_date').tail(days)

            # 重置索引
            df = df.reset_index(drop=True)

            return df

        except Exception as e:
            print(f"AKShare: Failed to fetch daily data for {code}: {e}")
            return None

    def fetch_realtime(self, codes: list[str]) -> Optional[pd.DataFrame]:
        """批量获取实时行情"""
        if not self.available:
            return None

        try:
            df = ak.stock_zh_a_spot_em()

            if df is None or df.empty:
                return None

            # 过滤指定股票
            df = df[df['代码'].isin(codes)]

            return df

        except Exception as e:
            print(f"AKShare: Failed to fetch realtime quotes: {e}")
            return None

    def get_stock_info(self, code: str) -> Optional[dict]:
        """获取股票基本信息"""
        if not self.available:
            return None

        try:
            info = ak.stock_individual_info_em(symbol=code)

            if info is None or info.empty:
                return None

            info_dict = dict(zip(info['item'], info['value']))

            return {
                'code': code,
                'name': info_dict.get('股票名称', ''),
                'industry': info_dict.get('行业', ''),
                'exchange': 'SH' if code.startswith('6') else 'SZ',
            }

        except Exception:
            return None
