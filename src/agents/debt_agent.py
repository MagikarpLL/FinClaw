"""负债规划Agent"""
from ..models.family_strength import FamilyStrengthResult
from .base import BaseAgent


class DebtAgent(BaseAgent):
    name = "负债规划Agent"
    description = "分析现有负债并提供还款策略建议"

    def __init__(self):
        super().__init__()

    def run(self, input_data: dict) -> dict:
        family_data = input_data.get("family_strength", {})
        family = FamilyStrengthResult(**family_data) if family_data else FamilyStrengthResult()

        debt_analysis = self._analyze_debt(family)
        repayment_strategy = self._generate_repayment_strategy(family, debt_analysis)

        return {
            "agent": self.name,
            "current_debt": debt_analysis,
            "repayment_strategy": repayment_strategy,
        }

    def _analyze_debt(self, family: FamilyStrengthResult) -> dict:
        debt_ratio = family.debt_to_income_ratio
        total_debt = family.total_debt
        monthly_expense = family.monthly_expense

        if debt_ratio > 70:
            status = "高负债"
            status_desc = "负债水平过高，还款压力较大"
            risk = "高"
        elif debt_ratio > 50:
            status = "偏高"
            status_desc = "负债水平偏高，需要注意"
            risk = "中高"
        elif debt_ratio > 30:
            status = "适中"
            status_desc = "负债水平合理"
            risk = "中"
        else:
            status = "优良"
            status_desc = "负债水平良好，还有加杠杆空间"
            risk = "低"

        return {
            "total_debt": total_debt,
            "debt_to_income_ratio": round(debt_ratio, 1),
            "monthly_expense": monthly_expense,
            "status": status,
            "status_desc": status_desc,
            "risk": risk,
        }

    def _generate_repayment_strategy(self, family: FamilyStrengthResult, debt_analysis: dict) -> dict:
        debt_ratio = debt_analysis["debt_to_income_ratio"]

        if debt_ratio > 70:
            priority = "尽快还清高息负债"
            strategy = [
                "优先偿还利率较高的消费贷、信用卡",
                "考虑债务整合，将高息负债转为低息贷款",
                "暂停新增投资，集中还债",
                "增加收入来源，加快还款速度",
            ]
        elif debt_ratio > 50:
            priority = "控制负债增长"
            strategy = [
                "控制信用卡消费，避免产生新的高息负债",
                "制定还款计划，设定每月还款目标",
                "考虑提前还部分房贷",
            ]
        elif debt_ratio > 30:
            priority = "保持合理负债"
            strategy = [
                "维持现有负债水平",
                "注意月还款不超过收入的40%",
                "如有闲钱可考虑部分提前还款",
            ]
        else:
            priority = "负债状况良好"
            strategy = [
                "保持现有负债结构",
                "如有合适机会可适当增加杠杆",
                "注意控制消费负债",
            ]

        return {
            "priority": priority,
            "strategy": strategy,
            "max_acceptable_debt_ratio": "40%",
            "warning": "负债收入比不宜超过50%" if debt_ratio <= 50 else "当前负债较高，请谨慎",
        }
