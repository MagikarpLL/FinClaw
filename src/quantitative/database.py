"""数据库连接和会话管理"""
from typing import Optional
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from sqlalchemy.pool import StaticPool

BASE_DIR = Path(__file__).parent.parent.parent
DB_PATH = BASE_DIR / "data" / "finclaw_quant.db"

# 创建共享的Base
Base = declarative_base()

__all__ = ["Base"]


class Database:
    """数据库管理类"""

    _instance: Optional["Database"] = None

    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_path = str(DB_PATH)

        # 创建目录
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)

        # SQLite连接
        self.engine = create_engine(
            f"sqlite:///{db_path}",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
            echo=False,
        )

        # 创建表
        Base.metadata.create_all(self.engine)

        # 会话工厂
        self.SessionLocal = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)

    @classmethod
    def get_instance(cls) -> "Database":
        """单例模式获取实例"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def get_session(self) -> Session:
        """获取新会话"""
        return self.SessionLocal()

    def close(self):
        """关闭连接"""
        if self._instance:
            self._instance.engine.dispose()
            self._instance = None


# 导入所有模型以创建表
from .models import StockPool, DailyPrice, FactorValues, TradingSignal, PositionRecommendation
