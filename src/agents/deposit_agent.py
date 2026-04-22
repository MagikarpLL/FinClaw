"""存款规划Agent"""
from ..models.family_strength import FamilyStrengthResult
from ..models.personality import PersonalityResult
from .base import BaseAgent


class DepositAgent(BaseAgent):
    name = "存款规划Agent"
    description = "分析存款需求和推荐存款类型"

    def __init__(self):
        super().__init__()

    def run(self, input_data: dict) -> dict:
        family_data = input_data.get("family_strength", {})
        personality_data = input_data.get("personality", {})
        investment_ratio = input_data.get("investment_ratio", 0.5)

        family = FamilyStrengthResult(**family_data) if family_data else FamilyStrengthResult()
        personality = PersonalityResult(**personality_data) if personality_data else PersonalityResult()

        recommended_savings_ratio = self._calculate_savings_ratio(family, personality, investment_ratio)
        deposit_types = self._recommend_deposit_types(family, recommended_savings_ratio)

        return {
            "agent": self.name,
            "recommended_savings_ratio": f"{recommended_savings_ratio:.0%}",
            "deposit_types": deposit_types,
            "analysis": self._generate_analysis(family, recommended_savings_ratio),
        }

    def _calculate_savings_ratio(
        self,
        family: FamilyStrengthResult,
        personality: PersonalityResult,
        investment_ratio: float,
    ) -> float:
        base_savings = 1.0 - investment_ratio

        emergency_ratio = min(family.family_size * 0.05 + 0.1, 0.25)

        if personality.neuroticism > 4.0:
            emergency_ratio += 0.05

        if family.net_assets < 50:
            emergency_ratio += 0.10

        recommended = max(emergency_ratio, base_savings)
        return min(recommended, 0.60)

    def _recommend_deposit_types(self, family: FamilyStrengthResult, savings_ratio: float) -> list[dict]:
        total_assets = family.total_assets * 10000
        recommended_savings = total_assets * savings_ratio

        deposit_types = [
            {
                "type": "活期存款",
                "ratio": 0.20,
                "amount": recommended_savings * 0.20,
                "purpose": "日常开支和应急备用",
                "note": "保持流动性，随时可取",
            },
            {
                "type": "定期存款（1年）",
                "ratio": 0.40,
                "amount": recommended_savings * 0.40,
                "purpose": "稳健增值",
                "note": "利率约1.5-2.0%",
            },
            {
                "type": "大额存单（1年）",
                "ratio": 0.25,
                "amount": recommended_savings * 0.25,
                "purpose": "锁定较高利率",
                "note": "起购20万，利率约2.1%",
            },
            {
                "type": "定期存款（3年）",
                "ratio": 0.15,
                "amount": recommended_savings * 0.15,
                "purpose": "长期稳健",
                "note": "利率约2.5-3.0%",
            },
        ]

        if recommended_savings < 200000:
            deposit_types = [d for d in deposit_types if d["type"] != "大额存单（1年）"]
            for d in deposit_types:
                if d["type"] == "活期存款":
                    d["ratio"] = 0.25
                elif d["type"] == "定期存款（1年）":
                    d["ratio"] = 0.50

        return deposit_types

    def _generate_analysis(self, family: FamilyStrengthResult, savings_ratio: float) -> str:
        lines = [
            f"根据您的家庭情况，建议存款比例为{savings_ratio:.0%}。",
            "",
            f"家庭净资产{family.net_assets:.1f}万元，需预留足够的应急资金。",
        ]

        if family.dependents > 0:
            lines.append(f"您有{family.dependents}位被抚养/赡养人，建议适当提高流动资金比例。")

        if family.net_assets < 50:
            lines.append("当前净资产较低，建议优先积累储蓄。")

        return "\n".join(lines)
