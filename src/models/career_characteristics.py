"""职业特征结果模型"""
from pydantic import BaseModel


CAREER_BETA_LEVELS = {
    (1.0, 1.8): "高贝塔",
    (1.8, 2.6): "中高贝塔",
    (2.6, 3.4): "中贝塔",
    (3.4, 4.2): "低贝塔",
    (4.2, 5.0): "无贝塔",
}


def get_career_beta_level(score: float) -> str:
    for (low, high), label in CAREER_BETA_LEVELS.items():
        if low <= score < high:
            return label
    return "无贝塔"


class CareerCharacteristicsResult(BaseModel):
    industry_beta_score: float = 0.0
    income_stability_score: float = 0.0
    career_stage_score: float = 0.0
    overall_score: float = 0.0

    industry_beta_level: str = ""
    income_stability_level: str = ""
    career_stage_level: str = ""
    overall_level: str = ""

    human_capital_risk: str = ""
    recommended_stock_ratio_adjustment: float = 0.0

    def calculate(self):
        self.industry_beta_level = get_career_beta_level(self.industry_beta_score)
        self.income_stability_level = get_career_beta_level(self.income_stability_score)
        self.career_stage_level = get_career_beta_level(self.career_stage_score)
        self.overall_level = get_career_beta_level(self.overall_score)

        if self.industry_beta_score <= 2.0:
            self.human_capital_risk = "高"
            self.recommended_stock_ratio_adjustment = -0.10
        elif self.industry_beta_score <= 3.0:
            self.human_capital_risk = "中"
            self.recommended_stock_ratio_adjustment = 0.0
        else:
            self.human_capital_risk = "低"
            self.recommended_stock_ratio_adjustment = 0.05

    def to_summary(self) -> str:
        return (
            f"行业贝塔: {self.industry_beta_score:.1f}（{self.industry_beta_level}）\n"
            f"收入稳定性: {self.income_stability_score:.1f}（{self.income_stability_level}）\n"
            f"职业阶段: {self.career_stage_score:.1f}（{self.career_stage_level}）\n"
            f"人力资本风险: {self.human_capital_risk}"
        )
