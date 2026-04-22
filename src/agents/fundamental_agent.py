"""基本面分析Agent"""
from typing import Any

from ..models.family_strength import FamilyStrengthResult
from ..tools.market_data import MarketDataTool
from .base import BaseAgent


class FundamentalAgent(BaseAgent):
    """基本面分析Agent - 负责宏观经济和行业基本面分析"""

    name = "基本面分析师"
    description = "分析宏观经济和基本面数据，判断市场环境，为投资决策提供基础支撑"

    def __init__(self):
        super().__init__()
        self.market_tool = MarketDataTool()

    def run(self, input_data: dict) -> dict[str, Any]:
        """执行基本面分析"""
        user_profile = input_data.get("user_profile", {})
        family_data = input_data.get("family_strength", {})

        # 获取宏观数据
        macro_data = self.market_tool.get_macro_data()
        index_data = self.market_tool.get_index_realtime()

        family = FamilyStrengthResult(**family_data) if family_data else None

        # 分析市场环境
        market_env = self._analyze_market_environment(macro_data, index_data)

        # 生成投资建议
        investment_advice = self._generate_investment_advice(market_env, family)

        # 风险评估
        risk_assessment = self._assess_risk(market_env, family)

        return {
            "agent": self.name,
            "agent_role": "宏观经济和基本面分析师",
            "data_source": "akshare" if self.market_tool.available else "mock",
            "market_environment": market_env,
            "investment_advice": investment_advice,
            "risk_assessment": risk_assessment,
            "macro_data": self._format_macro_data(macro_data),
            "confidence": self._calculate_confidence(market_env),
        }

    def _analyze_market_environment(self, macro_data: dict, index_data: list) -> dict[str, Any]:
        """分析市场环境"""
        data = macro_data.get("data", {}) if isinstance(macro_data, dict) else macro_data

        gdp = data.get("gdp_yoy", 5.0)
        pmi = data.get("pmi", 50)
        lpr = data.get("lpr_1y", 3.45)
        cpi = data.get("cpi_yoy", 0.3)

        # 计算综合环境评分 (0-1)
        score = 0.5

        # GDP评分
        if gdp >= 6:
            gdp_score = 1.0
        elif gdp >= 5.5:
            gdp_score = 0.85
        elif gdp >= 5:
            gdp_score = 0.7
        elif gdp >= 4:
            gdp_score = 0.4
        else:
            gdp_score = 0.2

        # PMI评分
        if pmi >= 52:
            pmi_score = 1.0
        elif pmi >= 50:
            pmi_score = 0.75
        elif pmi >= 48:
            pmi_score = 0.5
        else:
            pmi_score = 0.25

        # 货币政策评分 (LPR越低越宽松)
        if lpr <= 3.0:
            policy_score = 1.0
        elif lpr <= 3.5:
            policy_score = 0.75
        elif lpr <= 4.0:
            policy_score = 0.5
        else:
            policy_score = 0.3

        # 综合评分
        score = gdp_score * 0.4 + pmi_score * 0.35 + policy_score * 0.25

        # 判断环境
        if score >= 0.75:
            environment = "良好"
            verdict = "positive"
        elif score >= 0.5:
            environment = "一般"
            verdict = "neutral"
        else:
            environment = "较弱"
            verdict = "negative"

        # 指数分析
        index_analysis = self._analyze_indices(index_data)

        return {
            "environment": environment,
            "verdict": verdict,
            "score": round(score, 2),
            "gdp_yoy": gdp,
            "pmi": pmi,
            "lpr_1y": lpr,
            "cpi_yoy": cpi,
            "description": data.get("analysis", ""),
            "index_analysis": index_analysis,
            "components": {
                "gdp_score": round(gdp_score, 2),
                "pmi_score": round(pmi_score, 2),
                "policy_score": round(policy_score, 2),
            }
        }

    def _analyze_indices(self, indices: list) -> dict:
        """分析主要指数"""
        if not indices:
            return {"trend": "未知", "market_cap_trend": "震荡"}

        # 处理单个dict的情况（兼容测试）
        if isinstance(indices, dict):
            indices = [indices]

        total_change = 0
        count = 0
        for idx in indices:
            if not isinstance(idx, dict):
                continue
            change = idx.get("涨跌幅", 0)
            if isinstance(change, (int, float)):
                total_change += change
                count += 1

        avg_change = total_change / count if count > 0 else 0

        if avg_change > 1:
            trend = "上涨"
        elif avg_change > 0:
            trend = "小幅上涨"
        elif avg_change > -1:
            trend = "震荡"
        elif avg_change > -3:
            trend = "小幅下跌"
        else:
            trend = "下跌"

        return {
            "trend": trend,
            "avg_change": round(avg_change, 2),
            "index_count": len(indices),
        }

    def _generate_investment_advice(self, market_env: dict, family: FamilyStrengthResult) -> dict[str, Any]:
        """生成投资建议"""
        env_score = market_env.get("score", 0.5)
        env_verdict = market_env.get("verdict", "neutral")

        # 基础建议
        if env_verdict == "positive":
            advice = "市场环境良好，宏观经济支撑有力，建议适度增加投资比例"
            adjustment = 0.1
            position = "积极"
        elif env_verdict == "neutral":
            advice = "市场环境一般，建议维持当前配置，关注结构性机会"
            adjustment = 0.0
            position = "中性"
        else:
            advice = "市场环境较弱，建议降低投资比例，增加防御性配置"
            adjustment = -0.1
            position = "谨慎"

        # 结合家庭情况调整
        if family:
            if family.debt_to_income_ratio > 50:
                advice += "；注意您的负债比较高，建议优先控制负债"
                adjustment = min(adjustment, 0)

            if family.net_assets < 20:
                advice += "；净资产较低，建议保持足够的流动性"
                adjustment = min(adjustment, 0)

        return {
            "advice": advice,
            "position": position,
            "adjustment": adjustment,
            "adjustment_desc": f"{'+' if adjustment >= 0 else ''}{adjustment:.0%}",
            "confidence": env_score,
        }

    def _assess_risk(self, market_env: dict, family: FamilyStrengthResult) -> dict[str, Any]:
        """评估风险"""
        env_score = market_env.get("score", 0.5)

        # 市场风险
        if env_score >= 0.7:
            market_risk = "低"
        elif env_score >= 0.4:
            market_risk = "中"
        else:
            market_risk = "高"

        # 家庭风险
        if family:
            debt_ratio = family.debt_to_income_ratio
            if debt_ratio > 70:
                family_risk = "高"
            elif debt_ratio > 50:
                family_risk = "中高"
            elif debt_ratio > 30:
                family_risk = "中"
            else:
                family_risk = "低"
        else:
            family_risk = "中"

        return {
            "market_risk": market_risk,
            "family_risk": family_risk,
            "overall_risk": self._combine_risk(market_risk, family_risk),
        }

    def _combine_risk(self, market: str, family: str) -> str:
        risk_map = {"低": 1, "中": 2, "中高": 3, "高": 4}
        combined = risk_map.get(market, 2) + risk_map.get(family, 2)
        if combined <= 3:
            return "低"
        elif combined <= 5:
            return "中"
        elif combined <= 7:
            return "中高"
        else:
            return "高"

    def _format_macro_data(self, macro_data: dict) -> dict:
        """格式化宏观数据"""
        data = macro_data.get("data", {}) if isinstance(macro_data, dict) else macro_data
        return {
            "gdp_yoy": f"{data.get('gdp_yoy', 0):.1f}%",
            "pmi": f"{data.get('pmi', 0):.1f}",
            "lpr_1y": f"{data.get('lpr_1y', 0):.2f}%",
            "cpi_yoy": f"{data.get('cpi_yoy', 0):.1f}%",
        }

    def _calculate_confidence(self, market_env: dict) -> float:
        """计算分析置信度"""
        components = market_env.get("components", {})
        scores = [v for k, v in components.items() if isinstance(v, (int, float))]
        if not scores:
            return 0.5
        # 数据完整度
        return round(sum(scores) / len(scores), 2)
