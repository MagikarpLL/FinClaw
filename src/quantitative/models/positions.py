"""仓位建议模型"""
from datetime import datetime, date as date_type
from sqlalchemy import Column, Integer, String, Date, DECIMAL, Text, DateTime, Float

from ..database import Base


class PositionRecommendation(Base):
    """仓位建议表"""

    __tablename__ = "position_recommendations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    name = Column(String(100))
    trade_date = Column(Date, nullable=False, index=True)
    signal_id = Column(Integer)
    position_ratio = Column(DECIMAL(5, 2), nullable=False)  # 0.00-100.00
    risk_score = Column(DECIMAL(4, 2))
    fundamental_score = Column(DECIMAL(4, 2))
    final_score = Column(DECIMAL(4, 2))
    signal_strength = Column(DECIMAL(4, 2))
    reason = Column(Text)
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self) -> str:
        return f"<PositionRecommendation({self.code} {self.position_ratio}%)>"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "trade_date": self.trade_date.isoformat() if isinstance(self.trade_date, date_type) else self.trade_date,
            "position_ratio": float(self.position_ratio) if self.position_ratio else 0,
            "risk_score": float(self.risk_score) if self.risk_score else 0,
            "fundamental_score": float(self.fundamental_score) if self.fundamental_score else 0,
            "final_score": float(self.final_score) if self.final_score else 0,
            "signal_strength": float(self.signal_strength) if self.signal_strength else 0,
            "reason": self.reason,
        }
