"""风险承受力结果模型"""
from pydantic import BaseModel


RISK_TOLERANCE_LEVELS = {
    (1.0, 1.8): "非常保守",
    (1.8, 2.6): "保守",
    (2.6, 3.4): "中等",
    (3.4, 4.2): "积极",
    (4.2, 5.0): "非常积极",
}


def get_risk_level(score: float) -> str:
    for (low, high), label in RISK_TOLERANCE_LEVELS.items():
        if low <= score < high:
            return label
    return "非常积极"


class RiskToleranceResult(BaseModel):
    financial_elasticity: float = 0.0
    psychological_stress: float = 0.0
    drawdown_tolerance: float = 0.0
    overall_score: float = 0.0

    financial_elasticity_level: str = ""
    psychological_stress_level: str = ""
    drawdown_tolerance_level: str = ""
    overall_level: str = ""

    max_acceptable_drawdown: float = 0.0

    def calculate(self):
        self.financial_elasticity_level = get_risk_level(self.financial_elasticity)
        self.psychological_stress_level = get_risk_level(self.psychological_stress)
        self.drawdown_tolerance_level = get_risk_level(self.drawdown_tolerance)
        self.overall_level = get_risk_level(self.overall_score)

        if self.overall_score >= 4.0:
            self.max_acceptable_drawdown = 0.30
        elif self.overall_score >= 3.0:
            self.max_acceptable_drawdown = 0.20
        elif self.overall_score >= 2.0:
            self.max_acceptable_drawdown = 0.10
        else:
            self.max_acceptable_drawdown = 0.05

    def to_summary(self) -> str:
        return (
            f"财务弹性: {self.financial_elasticity:.1f}（{self.financial_elasticity_level}）\n"
            f"心理应激: {self.psychological_stress:.1f}（{self.psychological_stress_level}）\n"
            f"回撤容忍: {self.drawdown_tolerance:.1f}（{self.drawdown_tolerance_level}）\n"
            f"综合承受力: {self.overall_score:.1f}（{self.overall_level}）"
        )
