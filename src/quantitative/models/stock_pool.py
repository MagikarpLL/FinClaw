"""股票池模型"""
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer

from ..database import Base


class StockPool(Base):
    """股票池配置表"""

    __tablename__ = "stock_pool"

    code = Column(String(10), primary_key=True)
    name = Column(String(100), nullable=False)
    exchange = Column(String(10), nullable=False)  # SH/SZ
    industry = Column(String(50), nullable=True)
    source = Column(String(20), nullable=False)  # manual/dynamic
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self) -> str:
        return f"<StockPool({self.code} {self.name})>"

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "name": self.name,
            "exchange": self.exchange,
            "industry": self.industry,
            "source": self.source,
            "enabled": self.enabled,
        }
