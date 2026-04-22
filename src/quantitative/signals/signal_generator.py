"""信号生成器"""
from typing import List, Dict, Optional
from datetime import date
import pandas as pd

from ..factors import MAFactor, MACDFactor, RSIFactor, BollFactor, VolumeFactor


class SignalGenerator:
    """交易信号生成器"""

    def __init__(self):
        self.factors = {
            'ma': MAFactor((5, 10, 20, 60)),
            'macd': MACDFactor(),
            'rsi': RSIFactor(),
            'boll': BollFactor(),
            'volume': VolumeFactor(),
        }

    def calculate_all_factors(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算所有因子"""
        for factor in self.factors.values():
            df = factor.calculate(df)

        return df

    def generate_signals(self, df: pd.DataFrame, code: str) -> List[Dict]:
        """
        生成交易信号列表

        Returns:
            List of signal dicts with keys: code, signal_date, signal_type, strength, factors
        """
        if df.empty:
            return []

        signals = []

        # 获取最新一行数据
        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest

        # 1. 均线金叉信号
        if latest.get('ma_golden_cross', 0) == 1 or latest.get('ma_bullish', 0) == 1:
            ma_strength = self._calc_ma_strength(latest)
            signals.append({
                'code': code,
                'signal_date': latest.name if isinstance(latest.name, date) else date.today(),
                'signal_type': 'ma_golden_cross',
                'strength': ma_strength,
                'factors': {
                    'ma5': float(latest.get('ma5', 0)),
                    'ma20': float(latest.get('ma20', 0)),
                    'ma60': float(latest.get('ma60', 0)),
                }
            })

        # 2. 均线死叉信号
        if latest.get('ma_dead_cross', 0) == 1 or latest.get('ma_bearish', 0) == 1:
            signals.append({
                'code': code,
                'signal_date': latest.name if isinstance(latest.name, date) else date.today(),
                'signal_type': 'ma_dead_cross',
                'strength': 0.8,
                'factors': {'ma5': float(latest.get('ma5', 0)), 'ma20': float(latest.get('ma20', 0))}
            })

        # 3. MACD金叉信号
        if latest.get('macd_golden', 0) == 1:
            macd_strength = self._calc_macd_strength(latest)
            signals.append({
                'code': code,
                'signal_date': latest.name if isinstance(latest.name, date) else date.today(),
                'signal_type': 'macd_golden_cross',
                'strength': macd_strength,
                'factors': {
                    'dif': float(latest.get('dif', 0)),
                    'dea': float(latest.get('dea', 0)),
                    'macd_hist': float(latest.get('macd_hist', 0)),
                }
            })

        # 4. RSI超卖信号
        if latest.get('rsi_signal', 0) == -1:
            rsi_strength = self.factors['rsi'].calculate_strength(latest)
            signals.append({
                'code': code,
                'signal_date': latest.name if isinstance(latest.name, date) else date.today(),
                'signal_type': 'rsi_oversold',
                'strength': rsi_strength,
                'factors': {'rsi14': float(latest.get('rsi14', 0))}
            })

        # 5. 布林带下轨支撑信号
        if latest.get('boll_lower_break', 0) == 1:
            boll_strength = self.factors['boll'].calculate_strength(latest)
            signals.append({
                'code': code,
                'signal_date': latest.name if isinstance(latest.name, date) else date.today(),
                'signal_type': 'boll_lower_support',
                'strength': boll_strength,
                'factors': {
                    'boll_lower': float(latest.get('boll_lower', 0)),
                    'price': float(latest.get('adjusted_close', 0)),
                }
            })

        # 6. 放量信号（配合买入）
        if latest.get('volume_signal', 0) == 1 and signals:
            # 增加已有信号的强度
            for sig in signals:
                sig['strength'] = min(1.0, sig['strength'] * 1.2)
                sig['factors']['volume_ratio'] = float(latest.get('volume_ratio', 1))

        return signals

    def _calc_ma_strength(self, row: pd.Series) -> float:
        """计算均线信号强度"""
        ma5 = row.get('ma5', 0)
        ma20 = row.get('ma20', 0)
        ma60 = row.get('ma60', 0)

        if ma20 == 0 or ma60 == 0:
            return 0.5

        # 多头排列时，计算均线分散程度
        if ma5 > ma20 > ma60:
            deviation = (ma5 - ma60) / ma60
            return min(1.0, deviation / 0.1)  # 10%偏离度 = 1.0
        elif ma5 > ma20:
            return 0.7
        else:
            return 0.3

    def _calc_macd_strength(self, row: pd.Series) -> float:
        """计算MACD信号强度"""
        hist = row.get('macd_hist', 0)

        # 柱状图绝对值越大，信号越强
        strength = min(1.0, abs(hist) / 0.3)
        return strength

    def filter_strong_signals(self, signals: List[Dict], threshold: float = 0.5) -> List[Dict]:
        """过滤出强信号"""
        return [s for s in signals if s['strength'] >= threshold]
