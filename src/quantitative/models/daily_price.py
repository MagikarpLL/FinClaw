"""日线行情模型"""
from datetime import date
from sqlalchemy import Column, String, Date, DECIMAL, BigInteger, ForeignKey

from ..database import Base


class DailyPrice(Base):
    """日线行情数据（前复权）"""

    __tablename__ = "daily_price"

    code = Column(String(10), primary_key=True)
    trade_date = Column(Date, primary_key=True)
    open = Column(DECIMAL(10, 3))
    high = Column(DECIMAL(10, 3))
    low = Column(DECIMAL(10, 3))
    close = Column(DECIMAL(10, 3))
    volume = Column(BigInteger)
    adjusted_close = Column(DECIMAL(10, 3), nullable=False)

    def __repr__(self) -> str:
        return f"<DailyPrice({self.code} {self.trade_date})>"

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "trade_date": self.trade_date.isoformat() if isinstance(self.trade_date, date) else self.trade_date,
            "open": float(self.open) if self.open else 0,
            "high": float(self.high) if self.high else 0,
            "low": float(self.low) if self.low else 0,
            "close": float(self.close) if self.close else 0,
            "volume": int(self.volume) if self.volume else 0,
            "adjusted_close": float(self.adjusted_close) if self.adjusted_close else 0,
        }
