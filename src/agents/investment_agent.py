"""投资理财Agent"""
from typing import Any

from .base import BaseAgent
from .fundamental_agent import FundamentalAgent
from .sentiment_agent import SentimentAgent
from .market_timing_agent import MarketTimingAgent
from .stock_agent import StockAgent


class InvestmentAgent(BaseAgent):
    """投资理财Agent - 协调子分析师进行投资分析"""

    name = "投资理财总监"
    description = "协调基本面、舆情、时机、标的分析师，汇总形成综合投资建议"

    def __init__(self):
        super().__init__()
        self.fundamental_agent = FundamentalAgent()
        self.sentiment_agent = SentimentAgent()
        self.timing_agent = MarketTimingAgent()
        self.stock_agent = StockAgent()

    def run(self, input_data: dict) -> dict[str, Any]:
        """执行投资分析 - 协调各子分析师"""
        user_profile = input_data.get("user_profile", {})
        family_data = input_data.get("family_strength", {})
        investment_exp = input_data.get("investment_exp", {})
        risk_level = input_data.get("risk_level", "平衡型")
        can_buy_stock = input_data.get("can_buy_stock", False)

        # 准备各Agent输入
        analysis_input = {
            "user_profile": user_profile,
            "family_strength": family_data,
            "investment_exp": investment_exp,
            "risk_level": risk_level,
        }

        # 1. 基本面分析
        fundamental_result = self.fundamental_agent.run(analysis_input)

        # 2. 舆情分析
        sentiment_result = self.sentiment_agent.run(analysis_input)

        # 3. 时机分析（依赖基本面和舆情）
        timing_input = {
            "fundamental": fundamental_result,
            "sentiment": sentiment_result,
            "risk_level": risk_level,
        }
        timing_result = self.timing_agent.run(timing_input)

        # 4. 标的分析（依赖时机分析结果）
        stock_input = {
            **analysis_input,
            "can_buy_stock": can_buy_stock,
            "stock_analysis": {"market_status": timing_result.get("components", {}).get("market_score", {})},
        }
        stock_result = self.stock_agent.run(stock_input)

        # 5. 综合投资建议
        investment_advice = self._synthesize_advice(
            fundamental_result, sentiment_result, timing_result, stock_result, risk_level
        )

        return {
            "agent": self.name,
            "agent_role": "投资理财总监",
            "analyst_reports": {
                "fundamental": fundamental_result,
                "sentiment": sentiment_result,
                "timing": timing_result,
                "stock": stock_result,
            },
            "investment_advice": investment_advice,
            "summary": self._generate_summary(fundamental_result, sentiment_result, timing_result, stock_result),
        }

    def _synthesize_advice(
        self,
        fundamental: dict,
        sentiment: dict,
        timing: dict,
        stocks: dict,
        risk_level: str,
    ) -> dict[str, Any]:
        """综合各分析师建议"""
        # 时机评分
        timing_score = timing.get("timing_score", {})
        score = timing_score.get("adjusted_score", 0.5)

        # 情绪评分
        sentiment_data = sentiment.get("sentiment", {})
        sentiment_score = sentiment_data.get("score", 0.5)

        # 基本面评分
        market_env = fundamental.get("market_environment", {})
        fundamental_score = market_env.get("score", 0.5)

        # 综合评分
        timing_raw = timing.get("raw_score", timing.get("adjusted_score", 0.5))
        overall_score = timing_raw * 0.4 + sentiment_score * 0.3 + fundamental_score * 0.3

        # 生成建议
        if overall_score >= 0.65:
            recommendation = "当前市场机会较好，建议适度增加投资"
            risk_level_desc = "中等"
        elif overall_score >= 0.45:
            recommendation = "市场机会与风险并存，建议稳健操作"
            risk_level_desc = "偏低"
        else:
            recommendation = "市场风险较大，建议控制仓位"
            risk_level_desc = "较高"

        # 仓位建议
        position = timing.get("position_advice", {})
        recommended_position = position.get("recommended_percentage", "40%")

        # 风险提示
        warnings = []
        warnings.extend(fundamental.get("risk_assessment", {}).get("warnings", []))
        warnings.extend(sentiment.get("risk_warnings", []))
        warnings.extend(timing.get("risk_warnings", []))
        warnings.extend(stocks.get("warnings", []))

        # 推荐标的
        top_recommendations = []
        if stocks.get("recommendation_type") == "stock":
            top_recommendations = stocks.get("stock_recommendations", [])[:3]
        else:
            top_recommendations = stocks.get("fund_recommendations", [])[:3]

        return {
            "overall_score": round(overall_score, 2),
            "recommendation": recommendation,
            "risk_level": risk_level_desc,
            "position_advice": position,
            "recommended_position": recommended_position,
            "top_recommendations": top_recommendations,
            "warnings": list(set(warnings))[:5],  # 去重
        }

    def _generate_summary(
        self,
        fundamental: dict,
        sentiment: dict,
        timing: dict,
        stocks: dict,
    ) -> str:
        """生成投资分析摘要"""
        lines = []

        # 基本面
        env = fundamental.get("market_environment", {})
        lines.append(f"【基本面】{env.get('environment', '未知')}（评分{env.get('score', 0):.0%}）")

        # 情绪
        sent = sentiment.get("sentiment", {})
        lines.append(f"【情绪】{sent.get('level', '未知')}（评分{sent.get('score', 0):.0%}，趋势{sent.get('trend', '平稳')}）")

        # 时机
        tm = timing.get("timing_verdict", {})
        lines.append(f"【时机】{tm.get('verdict', '未知')}：{tm.get('description', '')}")

        # 仓位
        pos = timing.get("position_advice", {})
        lines.append(f"【仓位】建议{pos.get('recommended_percentage', 'N/A')}（{pos.get('action', '观望')}）")

        return " | ".join(lines)
