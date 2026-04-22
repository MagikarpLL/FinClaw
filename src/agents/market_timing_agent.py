"""市场时机Agent"""
from typing import Any

from .base import BaseAgent


class MarketTimingAgent(BaseAgent):
    """市场时机分析师 - 负责判断当前投资时机和仓位建议"""

    name = "市场时机分析师"
    description = "综合基本面和情绪面，判断当前是否适合投资，提供具体的仓位建议"

    def __init__(self):
        super().__init__()

    def run(self, input_data: dict) -> dict[str, Any]:
        """执行市场时机分析"""
        fundamental_data = input_data.get("fundamental", {})
        sentiment_data = input_data.get("sentiment", {})
        stock_data = input_data.get("stock_analysis", {})
        risk_level = input_data.get("risk_level", "平衡型")

        # 获取各维度评分
        fundamental_score = self._get_fundamental_score(fundamental_data)
        sentiment_score = self._get_sentiment_score(sentiment_data)
        market_score = self._get_market_score(stock_data)

        # 计算综合时机评分
        timing_score = self._calculate_timing_score(fundamental_score, sentiment_score, market_score)

        # 生成时机判断
        timing_verdict = self._generate_verdict(timing_score)

        # 生成仓位建议
        position_advice = self._generate_position_advice(timing_score, risk_level)

        # 生成操作建议
        action_suggestions = self._generate_action_suggestions(timing_score, timing_verdict, risk_level)

        return {
            "agent": self.name,
            "agent_role": "市场时机分析师",
            "timing_score": timing_score,
            "timing_verdict": timing_verdict,
            "position_advice": position_advice,
            "action_suggestions": action_suggestions,
            "components": {
                "fundamental_score": fundamental_score,
                "sentiment_score": sentiment_score,
                "market_score": market_score,
            },
            "risk_warnings": self._generate_warnings(timing_score, risk_level),
        }

    def _get_fundamental_score(self, fundamental_data: dict) -> dict[str, Any]:
        """获取基本面评分"""
        market_env = fundamental_data.get("market_environment", {})
        score = market_env.get("score", 0.5)
        verdict = market_env.get("verdict", "neutral")

        return {
            "score": score,
            "verdict": verdict,
            "description": f"基本面{verdict}，评分 {score:.0%}",
        }

    def _get_sentiment_score(self, sentiment_data: dict) -> dict[str, Any]:
        """获取情绪评分"""
        sentiment = sentiment_data.get("sentiment", {})
        score = sentiment.get("score", 0.5)
        level = sentiment.get("level", "中性")

        return {
            "score": score,
            "level": level,
            "trend": sentiment.get("trend", "平稳"),
            "description": f"情绪{level}，趋势{sentiment.get('trend', '平稳')}",
        }

    def _get_market_score(self, stock_data: dict) -> dict[str, Any]:
        """获取市场状态评分"""
        market_status = stock_data.get("market_status", {})
        status = market_status.get("status", "震荡")

        if status in ["强势"]:
            score = 0.75
        elif status in ["偏强"]:
            score = 0.65
        elif status == "震荡":
            score = 0.5
        elif status in ["偏弱"]:
            score = 0.35
        else:
            score = 0.25

        return {
            "score": score,
            "status": status,
            "description": f"市场{status}",
        }

    def _calculate_timing_score(self, fundamental: dict, sentiment: dict, market: dict) -> dict[str, Any]:
        """计算综合时机评分"""
        fund_score = fundamental.get("score", 0.5)
        sent_score = sentiment.get("score", 0.5)
        mkt_score = market.get("score", 0.5)

        # 权重分配
        # 基本面40%，情绪30%，市场状态30%
        timing_score = fund_score * 0.4 + sent_score * 0.3 + mkt_score * 0.3

        # 计算各维度得分
        scores = {
            "fundamental": fund_score,
            "sentiment": sent_score,
            "market": mkt_score,
        }

        # 判断是否有一致性（一致性越高，时机越明确）
        max_diff = max(scores.values()) - min(scores.values())

        if max_diff < 0.15:
            consistency = "高度一致"
            consistency_bonus = 0.05
        elif max_diff < 0.25:
            consistency = "基本一致"
            consistency_bonus = 0
        else:
            consistency = "分歧较大"
            consistency_bonus = -0.05

        # 调整后分数
        adjusted_score = max(0, min(1, timing_score + consistency_bonus))

        return {
            "raw_score": round(timing_score, 2),
            "adjusted_score": round(adjusted_score, 2),
            "consistency": consistency,
            "consistency_bonus": consistency_bonus,
            "scores": {k: round(v, 2) for k, v in scores.items()},
        }

    def _generate_verdict(self, timing_score: dict) -> dict[str, Any]:
        """生成时机判断"""
        score = timing_score.get("adjusted_score", 0.5)
        consistency = timing_score.get("consistency", "基本一致")

        if score >= 0.7:
            if consistency == "高度一致":
                verdict = "极佳"
                description = "多方形成共识，当前是较好的投资时机"
            else:
                verdict = "较好"
                description = "市场整体向好，可以考虑加仓"
        elif score >= 0.55:
            verdict = "一般"
            description = "市场机会与风险并存，建议谨慎操作"
        elif score >= 0.4:
            verdict = "较差"
            description = "市场偏弱，建议控制仓位，等待更好的时机"
        else:
            verdict = "很差"
            description = "市场时机不佳，建议保持低仓位或观望"

        return {
            "verdict": verdict,
            "description": description,
        }

    def _generate_position_advice(self, timing_score: dict, risk_level: str) -> dict[str, Any]:
        """生成仓位建议"""
        score = timing_score.get("adjusted_score", 0.5)

        # 风险等级对应基础仓位
        base_positions = {
            "保守型": 0.20,
            "稳健型": 0.30,
            "平衡型": 0.40,
            "进取型": 0.50,
            "激进型": 0.60,
        }
        base = base_positions.get(risk_level, 0.40)

        # 根据时机评分调整仓位
        if score >= 0.7:
            # 时机好，可以超出基础仓位
            if risk_level in ["进取型", "激进型"]:
                recommended = min(base * 1.3, 0.85)
            else:
                recommended = min(base * 1.2, 0.70)
            adjustment = recommended - base
        elif score >= 0.5:
            recommended = base
            adjustment = 0
        elif score >= 0.35:
            recommended = max(base * 0.7, 0.15)
            adjustment = recommended - base
        else:
            # 时机差，大幅降低仓位
            recommended = max(base * 0.5, 0.10)
            adjustment = recommended - base

        return {
            "recommended_position": round(recommended, 2),
            "recommended_percentage": f"{recommended:.0%}",
            "base_position": f"{base:.0%}",
            "adjustment": round(adjustment, 2),
            "adjustment_percentage": f"{adjustment:+.0%}",
            "action": "加仓" if adjustment > 0.05 else ("减仓" if adjustment < -0.05 else "维持"),
        }

    def _generate_action_suggestions(self, timing_score: dict, verdict: dict, risk_level: str) -> list[str]:
        """生成操作建议"""
        score = timing_score.get("adjusted_score", 0.5)
        ver = verdict.get("verdict", "一般")
        suggestions = []

        if score >= 0.7:
            suggestions.append("市场时机较好，可以适度加仓")
            if risk_level in ["进取型", "激进型"]:
                suggestions.append("考虑配置进攻性较强的标的")
            else:
                suggestions.append("可以选择估值合理的优质标的")
        elif score >= 0.5:
            suggestions.append("市场时机一般，建议观望或维持现有仓位")
            suggestions.append("可以关注结构性机会，如政策受益板块")
        else:
            suggestions.append("市场时机较差，建议控制仓位")
            suggestions.append("以防御为主，多看少动")
            if risk_level in ["保守型", "稳健型"]:
                suggestions.append("可以考虑增加债券或货币基金配置")

        # 一致性建议
        consistency = timing_score.get("consistency", "基本一致")
        if consistency == "分歧较大":
            suggestions.append("注意：当前市场分歧较大，操作需格外谨慎")

        return suggestions

    def _generate_warnings(self, timing_score: dict, risk_level: str) -> list[str]:
        """生成风险警告"""
        warnings = []
        score = timing_score.get("adjusted_score", 0.5)

        if score < 0.4:
            warnings.append("市场时机评分较低，注意控制风险")

        if risk_level in ["保守型", "稳健型"] and score < 0.5:
            warnings.append(f"您的风险偏好是{risk_level}，当前市场不适合高风险操作")

        consistency = timing_score.get("consistency", "基本一致")
        if consistency == "分歧较大":
            warnings.append("市场预期分歧较大，可能有较大波动")

        if not warnings:
            warnings.append("当前市场时机一般，请合理控制仓位")

        return warnings
