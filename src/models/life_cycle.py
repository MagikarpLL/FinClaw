"""生命周期结果模型"""
from pydantic import BaseModel


LIFE_CYCLE_LEVELS = {
    (1.0, 1.8): "早期",
    (1.8, 2.6): "成长期",
    (2.6, 3.4): "稳定期",
    (3.4, 4.2): "成熟期",
    (4.2, 5.0): "退休期",
}


def get_life_cycle_level(score: float) -> str:
    for (low, high), label in LIFE_CYCLE_LEVELS.items():
        if low <= score < high:
            return label
    return "退休期"


class LifeCycleResult(BaseModel):
    age_score: float = 0.0
    goal_timeline_score: float = 0.0
    liquidity_need_score: float = 0.0
    overall_score: float = 0.0

    age_level: str = ""
    goal_timeline_level: str = ""
    liquidity_need_level: str = ""
    overall_level: str = ""

    investment_horizon_years: int = 0
    liquidity_ratio_suggestion: float = 0.0

    def calculate(self):
        self.age_level = get_life_cycle_level(self.age_score)
        self.goal_timeline_level = get_life_cycle_level(self.goal_timeline_score)
        self.liquidity_need_level = get_life_cycle_level(self.liquidity_need_score)
        self.overall_level = get_life_cycle_level(self.overall_score)

        if self.age_score <= 2.0:
            self.investment_horizon_years = 20
        elif self.age_score <= 3.0:
            self.investment_horizon_years = 15
        elif self.age_score <= 4.0:
            self.investment_horizon_years = 10
        else:
            self.investment_horizon_years = 5

        if self.liquidity_need_score <= 2.0:
            self.liquidity_ratio_suggestion = 0.10
        elif self.liquidity_need_score <= 3.0:
            self.liquidity_ratio_suggestion = 0.20
        elif self.liquidity_need_score <= 4.0:
            self.liquidity_ratio_suggestion = 0.30
        else:
            self.liquidity_ratio_suggestion = 0.50

    def to_summary(self) -> str:
        return (
            f"年龄阶段: {self.age_score:.1f}（{self.age_level}）\n"
            f"目标期限: {self.goal_timeline_score:.1f}（{self.goal_timeline_level}）\n"
            f"流动性需求: {self.liquidity_need_score:.1f}（{self.liquidity_need_level}）\n"
            f"建议投资期限: {self.investment_horizon_years}年\n"
            f"建议流动性资产比例: {self.liquidity_ratio_suggestion:.0%}"
        )
