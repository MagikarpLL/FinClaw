"""家庭财富规划Orchestrator Agent"""
from typing import Any
from uuid import uuid4

from .base import BaseAgent
from .deposit_agent import DepositAgent
from .debt_agent import DebtAgent
from .investment_agent import InvestmentAgent


class OrchestratorAgent(BaseAgent):
    """家庭财富规划Orchestrator - 首席分析师，统筹协调各子分析师"""

    name = "家庭财富规划首席分析师"
    description = "作为首席分析师，统筹协调存款、负债、投资三位专家，汇总形成完整的家庭财富规划方案"

    def __init__(self):
        super().__init__()
        self.deposit_agent = DepositAgent()
        self.debt_agent = DebtAgent()
        self.investment_agent = InvestmentAgent()

    def run(self, input_data: dict) -> dict[str, Any]:
        """执行完整的家庭财富规划分析"""
        profile_id = input_data.get("profile_id", str(uuid4()))

        # 准备各领域输入数据
        family_input = {
            "family_strength": input_data.get("family_strength", {}),
            "personality": input_data.get("personality", {}),
            "investment_ratio": input_data.get("investment_ratio", 0.5),
        }

        debt_input = {
            "family_strength": input_data.get("family_strength", {}),
        }

        investment_input = {
            "user_profile": input_data,
            "family_strength": input_data.get("family_strength", {}),
            "investment_exp": input_data.get("investment_exp", {}),
            "risk_level": input_data.get("risk_level", "平衡型"),
            "can_buy_stock": input_data.get("can_buy_stock", False),
        }

        # 并行调用各分析师
        deposit_result = self.deposit_agent.run(family_input)
        debt_result = self.debt_agent.run(debt_input)
        investment_result = self.investment_agent.run(investment_input)

        # 首席分析师综合分析
        overall_plan = self._synthesize_plan(
            deposit_result, debt_result, investment_result, input_data
        )

        return {
            "agent": self.name,
            "agent_role": "首席分析师（Orchestrator）",
            "profile_id": profile_id,
            "deposit_plan": deposit_result,
            "debt_plan": debt_result,
            "investment_plan": investment_result,
            "overall_plan": overall_plan,
            "analyst_summary": self._generate_analyst_summary(deposit_result, debt_result, investment_result),
        }

    def _synthesize_plan(
        self,
        deposit: dict,
        debt: dict,
        investment: dict,
        input_data: dict,
    ) -> dict[str, Any]:
        """首席分析师综合各方观点，生成统一规划"""
        # 获取各分析师结论
        deposit_ratio = deposit.get("recommended_savings_ratio", "30%")
        debt_info = debt.get("current_debt", {})
        debt_status = debt_info.get("status", "适中")
        investment_advice = investment.get("investment_advice", {})
        investment_score = investment_advice.get("overall_score", 0.5)

        # 生成整体摘要
        summary = self._generate_summary(deposit, debt, investment)

        # 生成资产配置建议
        asset_allocation = self._generate_asset_allocation(deposit, debt, investment)

        # 生成操作清单
        action_items = self._generate_action_items(deposit, debt, investment)

        # 生成风险提示
        warnings = self._generate_warnings(deposit, debt, investment)

        # 生成规划置信度
        confidence = self._calculate_confidence(deposit, debt, investment)

        return {
            "summary": summary,
            "asset_allocation": asset_allocation,
            "action_items": action_items,
            "warnings": warnings,
            "confidence": confidence,
            "plan_id": str(uuid4()),
        }

    def _generate_summary(self, deposit: dict, debt: dict, investment: dict) -> str:
        """生成整体规划摘要"""
        deposit_ratio = deposit.get("recommended_savings_ratio", "30%")
        debt_info = debt.get("current_debt", {})
        debt_status = debt_info.get("status", "适中")
        debt_priority = debt.get("repayment_strategy", {}).get("priority", "")

        invest_advice = investment.get("investment_advice", {})
        invest_rec = invest_advice.get("recommendation", "")
        invest_score = invest_advice.get("overall_score", 0.5)

        # 根据综合评分生成总体评价
        if invest_score >= 0.65:
            overall_status = "机遇期"
            status_desc = "市场环境较好，可以积极布局"
        elif invest_score >= 0.45:
            overall_status = "平衡期"
            status_desc = "市场机会与风险并存，建议稳健操作"
        else:
            overall_status = "防御期"
            status_desc = "市场偏弱，建议控制风险"

        summary = f"""根据您的画像分析，我们认为当前属于{overall_status}（综合评分 {invest_score:.0%}）：

1. 存款规划：建议存款比例为{deposit_ratio}，保持足够的流动性。

2. 负债管理：当前负债状况{debt_status}，{debt_priority}。

3. 投资建议：{invest_rec}

{status_desc}"""

        return summary

    def _generate_asset_allocation(self, deposit: dict, debt: dict, investment: dict) -> dict[str, Any]:
        """生成资产配置建议"""
        deposit_ratio = deposit.get("recommended_savings_ratio", "30%")
        debt_info = debt.get("current_debt", {})
        debt_ratio = debt_info.get("debt_to_income_ratio", 30)

        position_advice = investment.get("investment_advice", {}).get("position_advice", {})
        recommended_position = position_advice.get("recommended_percentage", "40%")

        return {
            "savings": deposit_ratio,
            "savings_breakdown": deposit.get("deposit_types", []),
            "debt": f"{debt_ratio:.0f}%",
            "debt_status": debt_info.get("status", "适中"),
            "investment": recommended_position,
            "investment_breakdown": investment.get("investment_advice", {}).get("top_recommendations", []),
        }

    def _generate_action_items(self, deposit: dict, debt: dict, investment: dict) -> list[str]:
        """生成具体操作清单"""
        items = []

        # 存款建议
        for dt in deposit.get("deposit_types", [])[:3]:
            ratio = dt.get("ratio", 0)
            dtype = dt.get("type", "存款")
            purpose = dt.get("purpose", "")
            if ratio > 0.05:  # 只显示超过5%的存款类型
                items.append(f"配置{ratio:.0%}的{dtype}：{purpose}")

        # 负债建议
        strategies = debt.get("repayment_strategy", {}).get("strategy", [])
        for strategy in strategies[:2]:
            items.append(f"负债策略：{strategy}")

        # 投资建议
        recommendations = investment.get("investment_advice", {}).get("top_recommendations", [])
        for rec in recommendations[:3]:
            name = rec.get("name", "")
            rtype = rec.get("type", rec.get("fund_type", ""))
            items.append(f"关注{rtype}：{name}")

        return items

    def _generate_warnings(self, deposit: dict, debt: dict, investment: dict) -> list[str]:
        """生成风险提示"""
        warnings = []

        # 负债风险
        debt_risk = debt.get("current_debt", {}).get("risk", "低")
        if debt_risk in ["高", "中高"]:
            warnings.append(f"⚠️ 负债风险{debt_risk}：{debt.get('current_debt', {}).get('status_desc', '')}")

        # 投资风险
        invest_warnings = investment.get("investment_advice", {}).get("warnings", [])
        for warning in invest_warnings[:2]:
            warnings.append(f"⚠️ 投资提示：{warning}")

        # 市场时机风险
        timing = investment.get("analyst_reports", {}).get("timing", {})
        if timing.get("timing_score", {}).get("adjusted_score", 0.5) < 0.4:
            warnings.append("⚠️ 当前市场时机评分较低，建议控制仓位")

        if not warnings:
            warnings.append("✓ 当前各项风险均在可控范围内")

        return warnings

    def _calculate_confidence(self, deposit: dict, debt: dict, investment: dict) -> dict[str, Any]:
        """计算规划置信度"""
        # 各分析师置信度
        deposit_conf = deposit.get("confidence", 0.8)
        debt_conf = debt.get("confidence", 0.9)
        invest_conf = investment.get("investment_advice", {}).get("overall_score", 0.5)

        # 综合置信度
        overall = (deposit_conf + debt_conf + invest_conf) / 3

        # 数据完整度评估
        data_completeness = []
        if deposit.get("deposit_types"):
            data_completeness.append("存款分析")
        if debt.get("current_debt"):
            data_completeness.append("负债分析")
        if investment.get("investment_advice"):
            data_completeness.append("投资分析")

        return {
            "overall": round(overall, 2),
            "deposit_confidence": round(deposit_conf, 2),
            "debt_confidence": round(debt_conf, 2),
            "investment_confidence": round(invest_conf, 2),
            "data_coverage": data_completeness,
        }

    def _generate_analyst_summary(self, deposit: dict, debt: dict, investment: dict) -> dict[str, str]:
        """生成各分析师摘要"""
        return {
            "deposit_expert": f"存款分析师建议配置{deposit.get('recommended_savings_ratio', '30%')}存款",
            "debt_expert": f"负债分析师评估当前{debt.get('current_debt', {}).get('status', '适中')}，{debt.get('repayment_strategy', {}).get('priority', '')}",
            "investment_expert": f"投资总监综合评分{investment.get('investment_advice', {}).get('overall_score', 0):.0%}，{investment.get('investment_advice', {}).get('recommendation', '')}",
        }
