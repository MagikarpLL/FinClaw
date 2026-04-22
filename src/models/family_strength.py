"""家庭实力结果模型"""
from pydantic import BaseModel, Field


AGE_STAGE_MAP = {
    1: "形成期（25岁以下）",
    2: "成长期（25-35岁）",
    3: "稳定期（35-50岁）",
    4: "维持期（50-60岁）",
    5: "退休期（60岁以上）",
}

PROPERTY_STATUS_MAP = {
    0: "无房产",
    1: "有一套房产（还有房贷）",
    2: "有一套房产（无房贷）",
    3: "有两套及以上房产",
}


class FamilyStrengthResult(BaseModel):
    monthly_income: float = 0.0
    annual_income: float = 0.0
    total_assets: float = 0.0
    liquid_assets: float = 0.0
    property_status: int = 0
    total_debt: float = 0.0
    monthly_expense: float = 0.0
    debt_ratio: int = 0
    family_size: int = 0
    dependents: int = 0
    age_stage: int = 0

    @property
    def debt_to_income_ratio(self) -> float:
        if self.monthly_income > 0:
            return (self.monthly_expense / self.monthly_income) * 100
        return 0.0

    @property
    def net_assets(self) -> float:
        return self.total_assets - self.total_debt

    @property
    def liquid_ratio(self) -> float:
        if self.total_assets > 0:
            return (self.liquid_assets / self.total_assets) * 100
        return 0.0

    def to_summary(self) -> str:
        return (
            f"月收入: {self.monthly_income:.0f}元\n"
            f"年收入: {self.annual_income:.0f}元\n"
            f"总资产: {self.total_assets:.1f}万元\n"
            f"流动资产: {self.liquid_assets:.1f}万元\n"
            f"净资产: {self.net_assets:.1f}万元\n"
            f"房产状况: {PROPERTY_STATUS_MAP.get(self.property_status, '未知')}\n"
            f"负债总额: {self.total_debt:.1f}万元\n"
            f"月固定支出: {self.monthly_expense:.0f}元\n"
            f"负债收入比: {self.debt_to_income_ratio:.1f}%\n"
            f"家庭人口: {self.family_size}人\n"
            f"被抚养/赡养人数: {self.dependents}人\n"
            f"年龄阶段: {AGE_STAGE_MAP.get(self.age_stage, '未知')}"
        )
