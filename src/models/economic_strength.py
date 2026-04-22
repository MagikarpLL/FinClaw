"""经济实力结果模型"""
from pydantic import BaseModel


ECONOMIC_STRENGTH_LEVELS = {
    (1.0, 1.8): "较弱",
    (1.8, 2.6): "一般",
    (2.6, 3.4): "良好",
    (3.4, 4.2): "较强",
    (4.2, 5.0): "很强",
}


def get_economic_level(score: float) -> str:
    for (low, high), label in ECONOMIC_STRENGTH_LEVELS.items():
        if low <= score < high:
            return label
    return "很强"


class EconomicStrengthResult(BaseModel):
    income_score: float = 0.0
    assets_score: float = 0.0
    debt_score: float = 0.0
    overall_score: float = 0.0

    income_level: str = ""
    assets_level: str = ""
    debt_level: str = ""
    overall_level: str = ""

    monthly_income: float = 0.0
    total_assets: float = 0.0
    total_debt: float = 0.0
    net_assets: float = 0.0

    def calculate(self):
        self.income_level = get_economic_level(self.income_score)
        self.assets_level = get_economic_level(self.assets_score)
        self.debt_level = get_economic_level(self.debt_score)
        self.overall_level = get_economic_level(self.overall_score)
        self.net_assets = self.total_assets - self.total_debt

    def to_summary(self) -> str:
        return (
            f"收入状况: {self.income_score:.1f}（{self.income_level}）\n"
            f"资产状况: {self.assets_score:.1f}（{self.assets_level}）\n"
            f"负债状况: {self.debt_score:.1f}（{self.debt_level}）\n"
            f"综合实力: {self.overall_score:.1f}（{self.overall_level}）\n"
            f"净资产: {self.net_assets:.1f}万元"
        )
