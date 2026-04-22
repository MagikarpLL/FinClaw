"""因子值模型"""
from datetime import date as date_type
from sqlalchemy import Column, String, Date, DECIMAL

from ..database import Base


class FactorValues(Base):
    """因子计算结果表"""

    __tablename__ = "factor_values"

    code = Column(String(10), primary_key=True)
    trade_date = Column(Date, primary_key=True)

    # 均线因子
    ma5 = Column(DECIMAL(10, 3))
    ma10 = Column(DECIMAL(10, 3))
    ma20 = Column(DECIMAL(10, 3))
    ma60 = Column(DECIMAL(10, 3))

    # MACD因子
    dif = Column(DECIMAL(10, 4))
    dea = Column(DECIMAL(10, 4))
    macd_hist = Column(DECIMAL(10, 4))

    # RSI因子
    rsi14 = Column(DECIMAL(6, 2))

    # 布林带因子
    boll_upper = Column(DECIMAL(10, 3))
    boll_middle = Column(DECIMAL(10, 3))
    boll_lower = Column(DECIMAL(10, 3))

    # 成交量因子
    volume_ratio = Column(DECIMAL(6, 2))

    def __repr__(self) -> str:
        return f"<FactorValues({self.code} {self.trade_date})>"

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "trade_date": self.trade_date.isoformat() if isinstance(self.trade_date, date_type) else self.trade_date,
            "ma5": float(self.ma5) if self.ma5 else None,
            "ma10": float(self.ma10) if self.ma10 else None,
            "ma20": float(self.ma20) if self.ma20 else None,
            "ma60": float(self.ma60) if self.ma60 else None,
            "dif": float(self.dif) if self.dif else None,
            "dea": float(self.dea) if self.dea else None,
            "macd_hist": float(self.macd_hist) if self.macd_hist else None,
            "rsi14": float(self.rsi14) if self.rsi14 else None,
            "boll_upper": float(self.boll_upper) if self.boll_upper else None,
            "boll_middle": float(self.boll_middle) if self.boll_middle else None,
            "boll_lower": float(self.boll_lower) if self.boll_lower else None,
            "volume_ratio": float(self.volume_ratio) if self.volume_ratio else None,
        }
