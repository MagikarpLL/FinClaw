"""风险偏好结果模型"""
from pydantic import BaseModel, Field


RISK_LEVELS = {
    (1.0, 1.8): ("保守型", "您偏好低风险投资，追求资产安全，不愿承受本金损失。"),
    (1.8, 2.6): ("稳健型", "您倾向于稳健投资，愿意承担较小风险以获得略高于存款的收益。"),
    (2.6, 3.4): ("平衡型", "您愿意承担中等风险，追求收益与安全的平衡。"),
    (3.4, 4.2): ("进取型", "您追求较高收益，愿意承受较大市场波动。"),
    (4.2, 5.0): ("激进型", "您追求最大化收益，能承受较大的投资损失风险。"),
}


def get_risk_level(score: float) -> tuple[str, str]:
    for (low, high), (name, desc) in RISK_LEVELS.items():
        if low <= score < high:
            return name, desc
    return "激进型", RISK_LEVELS[(4.2, 5.0)][1]


class RiskPreferenceResult(BaseModel):
    risk_tolerance: float = 0.0
    risk_avoidance: float = 0.0
    total_score: float = 0.0
    level: str = ""
    description: str = ""

    def calculate(self):
        self.total_score = (self.risk_tolerance + self.risk_avoidance) / 2
        self.level, self.description = get_risk_level(self.total_score)

    def to_summary(self) -> str:
        return (
            f"风险承受能力: {self.risk_tolerance:.1f}\n"
            f"风险偏好总分: {self.total_score:.1f}\n"
            f"风险等级: {self.level}\n"
            f"说明: {self.description}"
        )
