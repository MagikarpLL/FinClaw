"""投资规划报告生成器"""
from datetime import datetime, timedelta
from typing import Any

from ..models.investment_profile import InvestmentProfile
from ..models.cognitive_level import CognitiveLevelResult
from ..models.economic_strength import EconomicStrengthResult
from ..models.risk_tolerance import RiskToleranceResult
from ..models.personality import PersonalityResult
from ..models.career_characteristics import CareerCharacteristicsResult
from ..models.life_cycle import LifeCycleResult


VALIDITY_DAYS = 180


class ReportGenerator:
    """生成综合投资规划报告"""

    def __init__(self):
        self.conflicts: list[str] = []

    def generate(
        self,
        cognitive: CognitiveLevelResult,
        economic: EconomicStrengthResult,
        risk_tolerance: RiskToleranceResult,
        personality: PersonalityResult,
        career: CareerCharacteristicsResult,
        life_cycle: LifeCycleResult,
        name: str = "",
    ) -> InvestmentProfile:
        """生成完整投资画像"""

        profile = InvestmentProfile(name=name)
        profile.created_at = datetime.now()
        profile.valid_until = datetime.now() + timedelta(days=VALIDITY_DAYS)

        profile.cognitive = cognitive
        profile.economic = economic
        profile.risk_tolerance = risk_tolerance
        profile.personality = personality
        profile.career = career
        profile.life_cycle = life_cycle

        self._determine_strategy_type(profile)
        self._determine_decision_style(profile)
        self._determine_holding_period(profile)
        self._calculate_asset_allocation(profile)
        self._calculate_stock_allocation(profile)
        self._calculate_fund_allocation(profile)
        self._generate_execution_plan(profile)
        self._detect_conflicts(profile)
        self._calculate_confidence(profile)

        profile.bias_warnings = personality.get_bias_warnings()
        profile.conflict_notes = self.conflicts

        return profile

    def _determine_strategy_type(self, profile: InvestmentProfile):
        risk_score = profile.risk_tolerance.overall_score
        economic_score = profile.economic.overall_score
        cognitive_score = profile.cognitive.overall_score

        combined = (risk_score * 0.4 + economic_score * 0.3 + cognitive_score * 0.3)

        if combined >= 4.2:
            profile.strategy_type = "激进型"
        elif combined >= 3.4:
            profile.strategy_type = "进取型"
        elif combined >= 2.6:
            profile.strategy_type = "平衡型"
        elif combined >= 1.8:
            profile.strategy_type = "稳健型"
        else:
            profile.strategy_type = "保守型"

    def _determine_decision_style(self, profile: InvestmentProfile):
        overconfidence = profile.personality.overconfidence
        herding = profile.personality.herding
        conscientiousness = profile.personality.conscientiousness

        if overconfidence >= 3.5 or herding >= 3.5:
            profile.decision_style = "直觉型"
        elif conscientiousness >= 3.5:
            profile.decision_style = "规则驱动"
        elif profile.cognitive.overall_score >= 3.5:
            profile.decision_style = "分析型"
        else:
            profile.decision_style = "委托型"

    def _determine_holding_period(self, profile: InvestmentProfile):
        time_pref = profile.personality.time_preference
        horizon = profile.life_cycle.investment_horizon_years

        if horizon <= 2:
            profile.holding_period = "超短线/短线"
        elif horizon <= 5:
            profile.holding_period = "中线"
        elif horizon <= 10:
            if time_pref >= 3.5:
                profile.holding_period = "中长线"
            else:
                profile.holding_period = "长线"
        else:
            profile.holding_period = "超长线"

    def _calculate_asset_allocation(self, profile: InvestmentProfile):
        risk = profile.risk_tolerance.overall_score
        life = profile.life_cycle.overall_score
        career_adj = profile.career.recommended_stock_ratio_adjustment

        stock_ratio = 0.0
        if risk >= 4.0:
            stock_ratio = 0.60
        elif risk >= 3.0:
            stock_ratio = 0.40
        elif risk >= 2.0:
            stock_ratio = 0.25
        else:
            stock_ratio = 0.10

        stock_ratio += career_adj
        stock_ratio = max(0.05, min(0.80, stock_ratio))

        bond_ratio = 0.0
        if risk >= 3.5:
            bond_ratio = 0.15
        elif risk >= 2.5:
            bond_ratio = 0.30
        elif risk >= 1.5:
            bond_ratio = 0.45
        else:
            bond_ratio = 0.60

        cash_ratio = profile.life_cycle.liquidity_ratio_suggestion

        profile.asset_allocation = {
            "stock_ratio": round(stock_ratio, 2),
            "bond_ratio": round(bond_ratio, 2),
            "cash_ratio": round(cash_ratio, 2),
            "other_ratio": round(1.0 - stock_ratio - bond_ratio - cash_ratio, 2),
        }

    def _calculate_stock_allocation(self, profile: InvestmentProfile):
        risk = profile.risk_tolerance.overall_score
        cognitive = profile.cognitive.overall_score

        if cognitive >= 3.5:
            value_ratio = 0.30
            growth_ratio = 0.40
            cycle_ratio = 0.20
            other_ratio = 0.10
        elif cognitive >= 2.5:
            value_ratio = 0.35
            growth_ratio = 0.30
            cycle_ratio = 0.20
            other_ratio = 0.15
        else:
            value_ratio = 0.40
            growth_ratio = 0.20
            cycle_ratio = 0.15
            other_ratio = 0.25

        if risk >= 3.5:
            growth_ratio += 0.15
            value_ratio -= 0.10
        elif risk <= 2.0:
            value_ratio += 0.10
            growth_ratio -= 0.05

        total = value_ratio + growth_ratio + cycle_ratio + other_ratio
        profile.stock_allocation = {
            "value_ratio": round(value_ratio / total, 2),
            "growth_ratio": round(growth_ratio / total, 2),
            "cycle_ratio": round(cycle_ratio / total, 2),
            "other_ratio": round(other_ratio / total, 2),
        }

    def _calculate_fund_allocation(self, profile: InvestmentProfile):
        risk = profile.risk_tolerance.overall_score
        time_pref = profile.personality.time_preference

        if time_pref >= 3.5:
            index_ratio = 0.50
            active_ratio = 0.30
            bond_fund_ratio = 0.15
            other_ratio = 0.05
        else:
            index_ratio = 0.30
            active_ratio = 0.40
            bond_fund_ratio = 0.20
            other_ratio = 0.10

        if risk <= 2.0:
            bond_fund_ratio += 0.15
            index_ratio -= 0.10
        elif risk >= 4.0:
            index_ratio += 0.10
            bond_fund_ratio -= 0.05

        total = index_ratio + active_ratio + bond_fund_ratio + other_ratio
        profile.fund_allocation = {
            "index_ratio": round(index_ratio / total, 2),
            "active_ratio": round(active_ratio / total, 2),
            "bond_fund_ratio": round(bond_fund_ratio / total, 2),
            "other_ratio": round(other_ratio / total, 2),
        }

    def _generate_execution_plan(self, profile: InvestmentProfile):
        bias_warnings = profile.personality.get_bias_warnings()

        plan = {
            "entry_strategy": self._get_entry_strategy(profile),
            "exit_strategy": self._get_exit_strategy(profile),
            "position_management": self._get_position_management(profile),
            "bias_reminders": bias_warnings,
        }

        profile.execution_plan = plan

    def _get_entry_strategy(self, profile: InvestmentProfile) -> str:
        time_pref = profile.personality.time_preference
        cognitive = profile.cognitive.overall_score

        if time_pref >= 3.5:
            return "定投为主，每月固定日期买入，避免择时"
        elif cognitive >= 3.0:
            return "分批建仓，逢低加仓，结合定投"
        else:
            return "全部定投，不进行主动择时"

    def _get_exit_strategy(self, profile: InvestmentProfile) -> str:
        risk = profile.risk_tolerance.overall_score
        disposition = profile.personality.disposition

        if disposition >= 3.5:
            base = "设置止损线（如-10%），触发必须执行"
        elif risk <= 2.0:
            base = "目标收益率止盈（如20%），到点必走"
        else:
            base = "分批止盈，保留部分仓位"

        return base

    def _get_position_management(self, profile: InvestmentProfile) -> str:
        max_drawdown = profile.risk_tolerance.max_acceptable_drawdown

        return f"单只股票最大仓位10%，组合整体回撤控制在{max_drawdown:.0%}以内"

    def _detect_conflicts(self, profile: InvestmentProfile):
        self.conflicts = []

        if profile.risk_tolerance.overall_score >= 4.0 and profile.economic.overall_score <= 2.0:
            msg = "冲突：风险承受力高但经济实力较弱。建议优先保障流动性，不过度追求高收益。"
            self.conflicts.append(msg)

        if profile.career.industry_beta_score <= 2.0 and profile.asset_allocation.get("stock_ratio", 0) >= 0.5:
            msg = "冲突：行业贝塔高（收入与市场高度相关）但股票配置较高。建议降低股票比例，对冲职业风险。"
            self.conflicts.append(msg)

        if profile.life_cycle.investment_horizon_years <= 3 and profile.asset_allocation.get("stock_ratio", 0) >= 0.4:
            msg = "冲突：投资期限较短但股票配置较高。建议增加债券或现金比例。"
            self.conflicts.append(msg)

        if profile.personality.loss_aversion >= 4.0 and profile.asset_allocation.get("stock_ratio", 0) >= 0.4:
            msg = "冲突：损失厌恶严重但股票配置较高。建议降低股票比例，减少情绪波动。"
            self.conflicts.append(msg)

    def _calculate_confidence(self, profile: InvestmentProfile):
        scores = [
            profile.cognitive.overall_score,
            profile.economic.overall_score,
            profile.risk_tolerance.overall_score,
            profile.personality.bias_total_score,
            profile.career.overall_score,
            profile.life_cycle.overall_score,
        ]

        avg = sum(scores) / len(scores)

        bias_penalty = (5.0 - profile.personality.bias_total_score) / 10.0

        profile.confidence_score = max(0.1, min(0.95, avg * 0.7 + bias_penalty * 0.3))
