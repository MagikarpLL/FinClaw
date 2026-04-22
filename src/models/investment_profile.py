"""综合投资画像模型"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from .cognitive_level import CognitiveLevelResult
from .economic_strength import EconomicStrengthResult
from .risk_tolerance import RiskToleranceResult
from .personality import PersonalityResult
from .career_characteristics import CareerCharacteristicsResult
from .life_cycle import LifeCycleResult


class InvestmentProfile(BaseModel):
    """综合投资画像"""

    id: str = Field(default_factory=lambda: datetime.now().strftime("%Y%m%d%H%M%S"))
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    valid_until: Optional[datetime] = None

    name: str = ""

    cognitive: Optional[CognitiveLevelResult] = None
    economic: Optional[EconomicStrengthResult] = None
    risk_tolerance: Optional[RiskToleranceResult] = None
    personality: Optional[PersonalityResult] = None
    career: Optional[CareerCharacteristicsResult] = None
    life_cycle: Optional[LifeCycleResult] = None

    strategy_type: str = ""
    decision_style: str = ""
    holding_period: str = ""

    asset_allocation: dict = Field(default_factory=dict)
    stock_allocation: dict = Field(default_factory=dict)
    fund_allocation: dict = Field(default_factory=dict)

    execution_plan: dict = Field(default_factory=dict)
    bias_warnings: list[str] = Field(default_factory=list)
    conflict_notes: list[str] = Field(default_factory=list)

    confidence_score: float = 0.0

    def is_expired(self) -> bool:
        if self.valid_until is None:
            return True
        return datetime.now() > self.valid_until

    def to_summary(self) -> str:
        lines = [
            f"【投资者画像】 ID: {self.id}",
            f"生成时间: {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}",
            f"有效期至: {self.valid_until.strftime('%Y-%m-%d') if self.valid_until else '无'}",
            "",
            f"策略类型: {self.strategy_type}",
            f"决策风格: {self.decision_style}",
            f"持有周期: {self.holding_period}",
            "",
            f"【综合评分】",
            f"置信度: {self.confidence_score:.0%}",
        ]
        if self.cognitive:
            lines.append("")
            lines.append(f"【认知水平】")
            lines.append(self.cognitive.to_summary())
        if self.economic:
            lines.append("")
            lines.append(f"【经济实力】")
            lines.append(self.economic.to_summary())
        if self.risk_tolerance:
            lines.append("")
            lines.append(f"【风险承受力】")
            lines.append(self.risk_tolerance.to_summary())
        if self.personality:
            lines.append("")
            lines.append(f"【性格特质】")
            lines.append(self.personality.to_summary())
        if self.career:
            lines.append("")
            lines.append(f"【职业特征】")
            lines.append(self.career.to_summary())
        if self.life_cycle:
            lines.append("")
            lines.append(f"【生命周期】")
            lines.append(self.life_cycle.to_summary())
        return "\n".join(lines)
