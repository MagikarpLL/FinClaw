"""量化引擎 - 多线程数据采集和因子计算"""
from typing import List, Dict, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, date
import pandas as pd

from .collectors.efinance_collector import EFinanceCollector
from .collectors.akshare_collector import AKShareCollector
from .signals.signal_generator import SignalGenerator
from .position.position_engine import PositionEngine
from .database import Database


@dataclass
class StockData:
    """股票数据容器"""
    code: str
    name: str
    industry: str
    exchange: str
    price_data: pd.DataFrame
    signals: List[Dict]
    risk_score: float
    fundamental_score: float


class QuantitativeEngine:
    """量化选股引擎"""

    def __init__(
        self,
        max_workers: int = 20,
        lookback_days: int = 250,
    ):
        """
        Args:
            max_workers: 最大并行工作线程数
            lookback_days: 回溯天数
        """
        self.max_workers = max_workers
        self.lookback_days = lookback_days
        self.db = Database.get_instance()

        # 数据采集器（优先efinance，失败则用akshare）
        self.ef_collector = EFinanceCollector()
        self.ak_collector = AKShareCollector()

        # 信号生成器
        self.signal_gen = SignalGenerator()

        # 仓位引擎
        self.position_engine = PositionEngine()

    def run_batch(self, codes: Optional[List[str]] = None) -> Dict:
        """
        执行批量量化计算

        Args:
            codes: 股票代码列表，None则使用股票池

        Returns:
            包含信号和仓位建议的结果字典
        """
        start_time = datetime.now()

        # 1. 获取股票池
        if codes is None:
            codes = self._get_stock_pool_codes()
            if not codes:
                return {"error": "股票池为空，请先添加股票", "positions": []}

        print(f"开始量化分析，共 {len(codes)} 只股票...")

        # 2. 并行采集数据
        stock_data_list = self._collect_batch(codes)
        stock_data_list = [s for s in stock_data_list if s.price_data is not None]

        if not stock_data_list:
            return {"error": "数据采集失败", "positions": []}

        print(f"数据采集完成，{len(stock_data_list)} 只股票有有效数据")

        # 3. 计算因子并生成信号
        signals = []
        for stock in stock_data_list:
            stock.signals = self._calculate_signals(stock)
            signals.extend(stock.signals)

        print(f"信号生成完成，共 {len(signals)} 个信号")

        # 4. 提取风险和基本面评分
        risk_scores = {s.code: s.risk_score for s in stock_data_list}
        fundamental_scores = {s.code: s.fundamental_score for s in stock_data_list}

        # 5. 计算仓位配比
        positions = self.position_engine.calculate_positions(
            signals, risk_scores, fundamental_scores
        )

        elapsed = (datetime.now() - start_time).total_seconds()

        return {
            "signals": signals,
            "positions": positions,
            "stats": {
                "total_stocks": len(codes),
                "valid_stocks": len(stock_data_list),
                "signal_count": len(signals),
                "elapsed_seconds": elapsed,
            }
        }

    def _get_stock_pool_codes(self) -> List[str]:
        """获取股票池中的股票代码"""
        session = self.db.get_session()
        try:
            from .models import StockPool
            stocks = session.query(StockPool).filter(StockPool.enabled == True).all()
            return [s.code for s in stocks]
        finally:
            session.close()

    def _collect_batch(self, codes: List[str]) -> List[StockData]:
        """并行采集多只股票数据"""
        results: List[StockData] = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(self._collect_single, code): code
                for code in codes
            }

            for future in as_completed(futures):
                code = futures[future]
                try:
                    stock_data = future.result()
                    if stock_data:
                        results.append(stock_data)
                except Exception as e:
                    print(f"采集 {code} 失败: {e}")

        return results

    def _collect_single(self, code: str) -> Optional[StockData]:
        """采集单只股票数据"""
        # 优先使用efinance
        df = self.ef_collector.fetch_daily(code, self.lookback_days)

        if df is None or df.empty:
            # 备用akshare
            df = self.ak_collector.fetch_daily(code, self.lookback_days)

        if df is None or df.empty:
            return None

        # 获取股票信息
        info = self.ef_collector.get_stock_info(code)
        if info is None:
            info = {"name": code, "industry": "", "exchange": "SH" if code.startswith("6") else "SZ"}

        # 模拟风险和基本面评分（实际应从外部数据源获取）
        risk_score = self._calc_risk_score(df)
        fundamental_score = self._calc_fundamental_score(df)

        return StockData(
            code=code,
            name=info.get("name", code),
            industry=info.get("industry", ""),
            exchange=info.get("exchange", "SH"),
            price_data=df,
            signals=[],
            risk_score=risk_score,
            fundamental_score=fundamental_score,
        )

    def _calculate_signals(self, stock: StockData) -> List[Dict]:
        """计算信号"""
        df = stock.price_data.copy()
        df.index = pd.DatetimeIndex(df['trade_date'])

        # 计算所有因子
        df = self.signal_gen.calculate_all_factors(df)

        # 生成信号
        return self.signal_gen.generate_signals(df, stock.code)

    def _calc_risk_score(self, df: pd.DataFrame) -> float:
        """
        计算风险评分 (0.0-1.0)

        基于波动率计算
        """
        if len(df) < 20:
            return 0.5

        # 计算日收益率波动率
        returns = df['adjusted_close'].pct_change().dropna()
        volatility = returns.std()

        # 波动率越高，风险越大
        # 年化波动率 30% = 高风险
        annualized_vol = volatility * (252 ** 0.5)

        if annualized_vol > 0.5:
            return 0.9
        elif annualized_vol > 0.3:
            return 0.7
        elif annualized_vol > 0.2:
            return 0.5
        elif annualized_vol > 0.1:
            return 0.3
        else:
            return 0.2

    def _calc_fundamental_score(self, df: pd.DataFrame) -> float:
        """
        计算基本面评分 (0.0-1.0)

        基于价格趋势和稳定性
        """
        if len(df) < 60:
            return 0.5

        # 最近60天趋势
        recent = df.tail(60)
        first_price = recent['adjusted_close'].iloc[0]
        last_price = recent['adjusted_close'].iloc[-1]

        if first_price == 0:
            return 0.5

        price_change = (last_price - first_price) / first_price

        # 趋势评分
        if price_change > 0.2:
            trend_score = 0.8
        elif price_change > 0.1:
            trend_score = 0.7
        elif price_change > 0:
            trend_score = 0.6
        elif price_change > -0.1:
            trend_score = 0.4
        else:
            trend_score = 0.2

        # 稳定性评分（波动越小越好）
        volatility = df['adjusted_close'].pct_change().std()
        stability_score = max(0.0, 1.0 - volatility * 10)

        return (trend_score * 0.6 + stability_score * 0.4)

    def add_to_pool(
        self,
        code: str,
        name: str,
        exchange: str = "SH",
        industry: str = "",
        source: str = "manual",
    ) -> bool:
        """
        添加股票到股票池

        Args:
            code: 股票代码
            name: 股票名称
            exchange: 交易所 (SH/SZ)
            industry: 所属行业
            source: 来源 (manual/dynamic)

        Returns:
            是否成功
        """
        session = self.db.get_session()
        try:
            from .models import StockPool
            existing = session.query(StockPool).filter(StockPool.code == code).first()
            if existing:
                existing.name = name
                existing.exchange = exchange
                existing.industry = industry
                existing.enabled = True
            else:
                stock = StockPool(
                    code=code,
                    name=name,
                    exchange=exchange,
                    industry=industry,
                    source=source,
                    enabled=True,
                )
                session.add(stock)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"添加股票失败: {e}")
            return False
        finally:
            session.close()

    def remove_from_pool(self, code: str) -> bool:
        """从股票池移除股票（软删除）"""
        session = self.db.get_session()
        try:
            from .models import StockPool
            stock = session.query(StockPool).filter(StockPool.code == code).first()
            if stock:
                stock.enabled = False
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            return False
        finally:
            session.close()

    def get_pool_stocks(self) -> List[Dict]:
        """获取股票池列表"""
        session = self.db.get_session()
        try:
            from .models import StockPool
            stocks = session.query(StockPool).filter(StockPool.enabled == True).all()
            return [s.to_dict() for s in stocks]
        finally:
            session.close()

    def save_signal(self, signal: Dict) -> bool:
        """保存信号到数据库"""
        session = self.db.get_session()
        try:
            from .models import TradingSignal
            ts = TradingSignal(
                code=signal['code'],
                signal_date=signal.get('signal_date', date.today()),
                signal_type=signal['signal_type'],
                strength=signal['strength'],
                factors=str(signal.get('factors', {})),
            )
            session.add(ts)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"保存信号失败: {e}")
            return False
        finally:
            session.close()

    def save_position(self, position: Dict) -> bool:
        """保存仓位建议到数据库"""
        session = self.db.get_session()
        try:
            from .models import PositionRecommendation
            pr = PositionRecommendation(
                code=position['code'],
                signal_type=position['signal_type'],
                position_ratio=position['position_ratio'],
                final_score=position['final_score'],
                risk_score=position['risk_score'],
                reason=position['reason'],
            )
            session.add(pr)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"保存仓位失败: {e}")
            return False
        finally:
            session.close()


# 便捷函数
_engine: Optional[QuantitativeEngine] = None


def get_engine(max_workers: int = 20) -> QuantitativeEngine:
    """获取引擎单例"""
    global _engine
    if _engine is None:
        _engine = QuantitativeEngine(max_workers=max_workers)
    return _engine