"""资产配置结果模型"""
from datetime import datetime

from pydantic import BaseModel, Field


class AssetAllocation(BaseModel):
    savings_ratio: float = 0.0
    debt_ratio: float = 0.0
    investment_ratio: float = 0.0
    stock_ratio: float = 0.0
    fund_ratio: float = 0.0
    bond_ratio: float = 0.0
    cash_ratio: float = 0.0
    recommendation: str = ""
    created_at: datetime = Field(default_factory=datetime.now)

    def to_summary(self) -> str:
        return (
            f"【资产配置建议】\n\n"
            f"存款比例: {self.savings_ratio:.0%}\n"
            f"负债比例: {self.debt_ratio:.0%}\n"
            f"投资比例: {self.investment_ratio:.0%}\n\n"
            f"投资细分:\n"
            f"  股票: {self.stock_ratio:.0%}\n"
            f"  基金: {self.fund_ratio:.0%}\n"
            f"  债券: {self.bond_ratio:.0%}\n"
            f"  现金: {self.cash_ratio:.0%}\n\n"
            f"建议说明:\n{self.recommendation}"
        )

    def to_table(self) -> list[dict]:
        return [
            {"类别": "存款", "比例": f"{self.savings_ratio:.0%}"},
            {"类别": "负债", "比例": f"{self.debt_ratio:.0%}"},
            {"类别": "投资", "比例": f"{self.investment_ratio:.0%}"},
            {"类别": "  股票", "比例": f"{self.stock_ratio:.0%}"},
            {"类别": "  基金", "比例": f"{self.fund_ratio:.0%}"},
            {"类别": "  债券", "比例": f"{self.bond_ratio:.0%}"},
            {"类别": "  现金", "比例": f"{self.cash_ratio:.0%}"},
        ]
