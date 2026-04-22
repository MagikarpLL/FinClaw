"""交易信号模型"""
from datetime import datetime, date as date_type
from sqlalchemy import Column, Integer, String, Date, DECIMAL, JSON, DateTime, ForeignKey

from ..database import Base


class TradingSignal(Base):
    """交易信号表"""

    __tablename__ = "trading_signals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(10), nullable=False, index=True)
    signal_date = Column(Date, nullable=False, index=True)
    signal_type = Column(String(30), nullable=False)  # golden_cross/dead_cross/...
    strength = Column(DECIMAL(4, 2), nullable=False)  # 0.00-1.00
    factors = Column(JSON)  # 触发因子详情
    price_at_signal = Column(DECIMAL(10, 3))
    created_at = Column(DateTime, default=datetime.now)

    def __repr__(self) -> str:
        return f"<TradingSignal({self.code} {self.signal_type} {self.strength})>"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "signal_date": self.signal_date.isoformat() if isinstance(self.signal_date, date_type) else self.signal_date,
            "signal_type": self.signal_type,
            "strength": float(self.strength) if self.strength else 0,
            "factors": self.factors,
            "price_at_signal": float(self.price_at_signal) if self.price_at_signal else None,
        }
