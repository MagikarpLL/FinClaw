"""仓位配比引擎"""
from typing import List, Dict, Optional
from datetime import date

from ..signals.signal_generator import SignalGenerator


class PositionEngine:
    """仓位配比计算引擎"""

    def __init__(self, max_position: float = 20.0):
        """
        Args:
            max_position: 单只股票最大仓位比例（%）
        """
        self.max_position = max_position
        self.signal_generator = SignalGenerator()

    def calculate_positions(
        self,
        signals: List[Dict],
        risk_scores: Dict[str, float],
        fundamental_scores: Dict[str, float],
    ) -> List[Dict]:
        """
        计算仓位配比

        Args:
            signals: 信号列表
            risk_scores: 各股票风险评分 {code: score}
            fundamental_scores: 各股票基本面评分 {code: score}

        Returns:
            仓位建议列表
        """
        positions = []

        # 按股票分组
        stock_signals: Dict[str, List[Dict]] = {}
        for sig in signals:
            code = sig['code']
            if code not in stock_signals:
                stock_signals[code] = []
            stock_signals[code].append(sig)

        for code, stock_sigs in stock_signals.items():
            # 计算综合信号强度
            signal_strength = self._calc_signal_strength(stock_sigs)

            # 获取风险评分
            risk_score = risk_scores.get(code, 0.5)

            # 获取基本面评分
            fundamental_score = fundamental_scores.get(code, 0.5)

            # 计算综合评分
            final_score = self._calc_final_score(signal_strength, risk_score, fundamental_score)

            # 计算仓位
            position_ratio = self._calc_position_ratio(final_score, risk_score)

            # 生成建议原因
            reason = self._generate_reason(stock_sigs, signal_strength, risk_score)

            positions.append({
                'code': code,
                'signal_type': stock_sigs[0]['signal_type'],
                'signal_strength': signal_strength,
                'risk_score': risk_score,
                'fundamental_score': fundamental_score,
                'final_score': final_score,
                'position_ratio': position_ratio,
                'reason': reason,
                'signals': stock_sigs,
            })

        # 按仓位比例排序
        positions.sort(key=lambda x: x['position_ratio'], reverse=True)

        return positions

    def _calc_signal_strength(self, signals: List[Dict]) -> float:
        """计算综合信号强度（多因子加权）"""
        if not signals:
            return 0.0

        # 因子权重
        weights = {
            'ma_golden_cross': 0.3,
            'macd_golden_cross': 0.3,
            'rsi_oversold': 0.2,
            'boll_lower_support': 0.2,
        }

        total_weight = 0.0
        weighted_sum = 0.0

        for sig in signals:
            sig_type = sig['signal_type']
            strength = sig['strength']
            weight = weights.get(sig_type, 0.2)

            weighted_sum += strength * weight
            total_weight += weight

        if total_weight == 0:
            return 0.0

        return weighted_sum / total_weight

    def _calc_final_score(
        self,
        signal_strength: float,
        risk_score: float,
        fundamental_score: float,
    ) -> float:
        """
        计算综合评分

        Formula: signal_strength × 0.4 + risk_score × 0.3 + fundamental_score × 0.3
        """
        return (
            signal_strength * 0.4 +
            risk_score * 0.3 +
            fundamental_score * 0.3
        )

    def _calc_position_ratio(self, final_score: float, risk_score: float) -> float:
        """
        计算仓位比例

        Args:
            final_score: 综合评分
            risk_score: 风险评分

        Returns:
            仓位比例（%）
        """
        # 基础仓位 = 综合评分 × 最大仓位
        base_position = final_score * self.max_position

        # 风险调整
        if risk_score > 0.7:
            adjustment = 0.5  # 高风险减半
        elif risk_score > 0.5:
            adjustment = 0.8
        else:
            adjustment = 1.0

        position = base_position * adjustment

        # 最少0，最多max_position
        return max(0.0, min(self.max_position, position))

    def _generate_reason(self, signals: List[Dict], signal_strength: float, risk_score: float) -> str:
        """生成建议原因"""
        reasons = []

        for sig in signals:
            sig_type = sig['signal_type']
            strength = sig['strength']

            if strength < 0.5:
                continue

            if sig_type == 'ma_golden_cross':
                reasons.append(f"均线金叉（强度{strength:.0%}）")
            elif sig_type == 'macd_golden_cross':
                reasons.append(f"MACD金叉（强度{strength:.0%}）")
            elif sig_type == 'rsi_oversold':
                reasons.append(f"RSI超卖（强度{strength:.0%}）")
            elif sig_type == 'boll_lower_support':
                reasons.append(f"布林带支撑（强度{strength:.0%}）")

        if not reasons:
            return "综合评分一般，建议轻仓"

        return "、".join(reasons) + "，建议买入"
