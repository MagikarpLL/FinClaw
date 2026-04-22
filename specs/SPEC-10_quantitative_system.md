# Phase 3: 量化因子系统

## 1. 概述

### 1.1 目标
构建高性能量化因子计算系统，实现：
- 多线程并行数据采集（AKShare + efinance东方财富）
- 基于TA-Lib的多因子计算（MA、MACD、RSI、布林带、成交量）
- 自定义因子策略与信号生成
- PostgreSQL数据存储
- 每日盘前自动生成仓位建议

### 1.2 系统定位
```
Phase 1: 画像问卷系统          ✅ 完成
Phase 2: 多Agent投研系统        ✅ 完成
Phase 3: 量化因子系统           📋 本文档
```

### 1.3 性能目标
| 指标 | 目标 |
|------|------|
| 股票数量 | 50-200只 |
| 单股票数据采集 | < 500ms |
| 单股票因子计算 | < 50ms |
| 200股票总耗时 | < 60s |
| 计算频率 | 每日盘前批量 |

---

## 2. 技术架构

### 2.1 技术栈

```
┌─────────────────────────────────────────────────────────────┐
│                      技术栈                                    │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  数据采集    │  efinance  │  AKShare  │  pandas  │         │
│              │  (东方财富)  │  (免费)    │          │         │
│  ────────────────────────────────────────────────────────    │
│  因子计算    │  TA-Lib    │  NumPy    │  Pandas  │         │
│              │  (C实现)    │           │          │         │
│  ────────────────────────────────────────────────────────    │
│  并行处理    │  ThreadPoolExecutor  │  asyncio  │            │
│  ────────────────────────────────────────────────────────    │
│  数据库      │  PostgreSQL  │  SQLAlchemy  │               │
│  ────────────────────────────────────────────────────────    │
│  入口        │  CLI (盘前调度)  │  FastAPI (可选)  │        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 系统架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                    Phase 3 量化因子系统                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐                                               │
│  │  stock_pool  │  股票池管理 (YAML + DB)                        │
│  └──────┬───────┘                                               │
│          │                                                        │
│          ▼                                                        │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              数据采集层 (ThreadPoolExecutor)                │   │
│  │  ┌────────┐  ┌────────┐       ┌────────┐              │   │
│  │  │efinance│  │ AKShare │  ... │efinance│   (20线程)   │   │
│  │  └────┬───┘  └────┬───┘       └───┬────┘              │   │
│  │       │            │               │                      │   │
│  │       ▼            ▼               ▼                      │   │
│  │  ┌─────────────────────────────────────────────┐         │   │
│  │  │           行情数据 (日线/分钟线)              │         │   │
│  │  └──────────────────────┬──────────────────────┘         │   │
│  └─────────────────────────┼───────────────────────────────┘   │
│                            │                                       │
│                            ▼                                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              因子计算层 (NumPy + TA-Lib)                  │   │
│  │                                                           │   │
│  │   MA(5,10,20,60)  │  MACD  │  RSI  │  Bollinger  │   │
│  │                                                           │   │
│  │   成交量因子   │  自定义因子   │  信号生成  │              │   │
│  │                                                           │   │
│  └──────────────────────────┬───────────────────────────────┘   │
│                             │                                       │
│                             ▼                                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              PostgreSQL 数据存储                            │   │
│  │   daily_price  │  factor_values  │  signals  │  positions │   │
│  └──────────────────────────┬───────────────────────────────┘   │
│                             │                                       │
│                             ▼                                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              仓位配比引擎                                    │   │
│  │   信号强度 × 0.4  +  风险评分 × 0.3  +  基本面 × 0.3     │   │
│  └──────────────────────────┬───────────────────────────────┘   │
│                             │                                       │
│                             ▼                                       │
│                    最终投资建议报告                                 │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 3. 数据库设计

### 3.1 ER图

```
┌─────────────────┐       ┌─────────────────┐
│   stock_pool    │       │  daily_price    │
├─────────────────┤       ├─────────────────┤
│ code (PK)       │──────▶│ code (FK)       │
│ name            │       │ trade_date (PK) │
│ exchange        │       │ open            │
│ industry        │       │ high            │
│ source          │       │ low             │
│ enabled         │       │ close           │
│ created_at      │       │ volume          │
│ updated_at      │       │ adjusted_close  │
└─────────────────┘       └─────────────────┘
                                    │
                                    ▼
                          ┌─────────────────┐
                          │ factor_values   │
                          ├─────────────────┤
                          │ code (FK)       │
                          │ trade_date (PK) │
                          │ ma5/10/20/60   │
                          │ macd/dif/dea    │
                          │ rsi14           │
                          │ boll_up/mid/low │
                          │ volume_ratio    │
                          └─────────────────┘
                                    │
                                    ▼
                          ┌─────────────────┐
                          │ trading_signals │
                          ├─────────────────┤
                          │ id (PK)         │
                          │ code (FK)       │
                          │ signal_date     │
                          │ signal_type     │
                          │ strength (0-1)  │
                          │ factors (JSON)  │
                          └─────────────────┘
                                    │
                                    ▼
                          ┌─────────────────┐
                          │ position_recs    │
                          ├─────────────────┤
                          │ id (PK)         │
                          │ code (FK)       │
                          │ signal_id (FK)  │
                          │ position_ratio   │
                          │ risk_score      │
                          │ fundamental_score│
                          │ final_score      │
                          │ trade_date      │
                          │ created_at      │
                          └─────────────────┘
```

### 3.2 表结构定义

```sql
-- 股票池配置
CREATE TABLE stock_pool (
    code VARCHAR(10) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    exchange VARCHAR(10) NOT NULL,  -- SH/SZ
    industry VARCHAR(50),
    source VARCHAR(20) NOT NULL,    -- 'manual'/'dynamic'
    enabled BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 日线行情数据（前复权）
CREATE TABLE daily_price (
    code VARCHAR(10),
    trade_date DATE,
    open DECIMAL(10,3),
    high DECIMAL(10,3),
    low DECIMAL(10,3),
    close DECIMAL(10,3),
    volume BIGINT,
    adjusted_close DECIMAL(10,3) NOT NULL,  -- 前复权
    PRIMARY KEY (code, trade_date)
);

CREATE INDEX idx_daily_price_date ON daily_price(trade_date);

-- 因子计算结果
CREATE TABLE factor_values (
    code VARCHAR(10),
    trade_date DATE,
    ma5 DECIMAL(10,3),
    ma10 DECIMAL(10,3),
    ma20 DECIMAL(10,3),
    ma60 DECIMAL(10,3),
    dif DECIMAL(10,4),
    dea DECIMAL(10,4),
    macd_hist DECIMAL(10,4),
    rsi14 DECIMAL(6,2),
    boll_upper DECIMAL(10,3),
    boll_middle DECIMAL(10,3),
    boll_lower DECIMAL(10,3),
    volume_ratio DECIMAL(6,2),
    PRIMARY KEY (code, trade_date)
);

-- 交易信号
CREATE TABLE trading_signals (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10),
    signal_date DATE NOT NULL,
    signal_type VARCHAR(30) NOT NULL,  -- golden_cross/dead_cross/rsi_overbought/...
    strength DECIMAL(4,2) NOT NULL,     -- 0.00-1.00
    factors JSONB,                       -- 触发因子详情
    price_at_signal DECIMAL(10,3),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_signals_date ON trading_signals(signal_date);
CREATE INDEX idx_signals_code ON trading_signals(code);

-- 仓位建议
CREATE TABLE position_recommendations (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10),
    name VARCHAR(100),
    trade_date DATE NOT NULL,
    signal_id INTEGER REFERENCES trading_signals(id),
    position_ratio DECIMAL(5,2) NOT NULL,   -- 0.00-100.00
    risk_score DECIMAL(4,2),
    fundamental_score DECIMAL(4,2),
    final_score DECIMAL(4,2),
    signal_strength DECIMAL(4,2),
    reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(code, trade_date)
);

CREATE INDEX idx_positions_date ON position_recommendations(trade_date);
```

---

## 4. 模块设计

### 4.1 目录结构

```
src/
├── quantitative/                # Phase 3 量化因子模块
│   ├── __init__.py
│   ├── config.py               # 配置管理
│   ├── database.py             # 数据库连接
│   ├── models/                 # SQLAlchemy模型
│   │   ├── __init__.py
│   │   ├── stock_pool.py
│   │   ├── daily_price.py
│   │   ├── factor_values.py
│   │   ├── signals.py
│   │   └── positions.py
│   ├── collectors/             # 数据采集
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── efinance_collector.py
│   │   └── akshare_collector.py
│   ├── factors/               # 因子计算
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── ma_factor.py
│   │   ├── macd_factor.py
│   │   ├── rsi_factor.py
│   │   ├── boll_factor.py
│   │   └── volume_factor.py
│   ├── signals/               # 信号生成
│   │   ├── __init__.py
│   │   └── signal_generator.py
│   ├── position/              # 仓位配比
│   │   ├── __init__.py
│   │   └── position_engine.py
│   ├── engine.py              # 主引擎
│   └── cli.py                 # CLI入口
```

### 4.2 核心模块

#### 4.2.1 数据采集器

```python
# collectors/efinance_collector.py
class EFinanceCollector:
    """东方财富数据采集"""

    def fetch_daily(self, code: str, days: int = 250) -> pd.DataFrame:
        """获取日线数据（前复权）"""
        df = ef.stock.get_quote_history(code)
        df = df[['日期','开盘','最高','最低','收盘','成交量','复权收盘']]
        df.columns = ['trade_date','open','high','low','close','volume','adjusted_close']
        return df

    def fetch_realtime(self, codes: list[str]) -> pd.DataFrame:
        """批量获取实时行情"""
        return ef.stock.get_realtime_quotes(codes)

    def fetch_industry(self, code: str) -> str:
        """获取所属行业"""
        return ef.stock.get_belong_industry(code).iloc[0]['板块名称']
```

#### 4.2.2 因子计算

```python
# factors/macd_factor.py
class MACDFactor:
    """MACD因子"""

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        close = df['adjusted_close'].values
        dif, dea, hist = talib.MACD(close, fast=12, slow=26, signal=9)

        df['dif'] = dif
        df['dea'] = dea
        df['macd_hist'] = hist
        return df

    def generate_signal(self, df: pd.DataFrame) -> pd.DataFrame:
        """金叉买入/死叉卖出"""
        df['macd_signal'] = 0
        # 金叉： DIF上穿DEA
        df.loc[(df['dif'] > df['dea']) & (df['dif'].shift(1) <= df['dea'].shift(1)), 'macd_signal'] = 1
        # 死叉： DIF下穿DEA
        df.loc[(df['dif'] < df['dea']) & (df['dif'].shift(1) >= df['dea'].shift(1)), 'macd_signal'] = -1
        return df
```

#### 4.2.3 主引擎

```python
# engine.py
class QuantitativeEngine:
    """量化因子主引擎"""

    def __init__(self, pool_size: int = 20):
        self.pool_size = pool_size
        self.collector = EFinanceCollector()
        self.db = Database()
        self.factors = [MAFactor(), MACDFactor(), RSIFactor(), BollFactor()]

    def run(self):
        """执行每日盘前计算"""
        # 1. 获取股票池
        stocks = self.db.get_enabled_stocks()

        # 2. 多线程采集+计算
        with ThreadPoolExecutor(max_workers=self.pool_size) as executor:
            futures = {
                executor.submit(self.process_stock, code): code
                for code in stocks
            }
            results = [f.result() for f in as_completed(futures)]

        # 3. 生成信号
        signals = self.signal_generator.generate(results)

        # 4. 计算仓位
        positions = self.position_engine.calculate(signals)

        # 5. 存储结果
        self.db.save_signals(signals)
        self.db.save_positions(positions)

        return positions

    def process_stock(self, code: str) -> dict:
        """单股票处理：采集+计算"""
        df = self.collector.fetch_daily(code)
        for factor in self.factors:
            df = factor.calculate(df)
        df = self.signal_generator.generate_signal(df)
        return {'code': code, 'data': df}
```

---

## 5. 因子策略规格

### 5.1 内置因子

| 因子 | 参数 | 信号类型 |
|------|------|---------|
| **MA** | period: 5/10/20/60 | golden_cross, dead_cross, price_break |
| **MACD** | fast:12, slow:26, signal:9 | macd_golden, macd_dead, macd_divergence |
| **RSI** | period: 14 | rsi_overbought (>70), rsi_oversold (<30) |
| **Bollinger** | period:20, nbdev:2 | boll_upper_break, boll_lower_break |
| **Volume** | ratio: 1.5 | volume_surge, volume_shrink |

### 5.2 信号强度计算

```python
def calculate_strength(factor_type: str, df: pd.DataFrame, row_idx: int) -> float:
    """
    因子信号强度 (0.0 - 1.0)
    """
    if factor_type == 'ma_golden_cross':
        # 均线金叉强度 = 短期均线/长期均线偏离度
        short = row['ma5']
        long = row['ma20']
        deviation = (short - long) / long
        return min(1.0, deviation / 0.05)  # 5%偏离度 = 1.0

    elif factor_type == 'macd':
        # MACD强度 = 柱状图绝对值 / 历史均值
        hist = abs(row['macd_hist'])
        hist_mean = df['macd_hist'].abs().mean()
        return min(1.0, hist / (hist_mean * 2))

    elif factor_type == 'rsi':
        # RSI远离中值程度
        rsi = row['rsi14']
        distance = abs(rsi - 50) / 50  # 距离50的距离
        return min(1.0, distance * 2)

    return 0.5  # 默认
```

---

## 6. 仓位配比算法

### 6.1 综合评分公式

```
final_score = signal_strength × 0.4 + risk_score × 0.3 + fundamental_score × 0.3

position_ratio = final_score × max_position × risk_adjustment
```

### 6.2 各维度计算

| 维度 | 计算方式 |
|------|---------|
| **signal_strength** | 各因子信号强度加权平均 |
| **risk_score** | 布林带开口 + 波动率 + RSI位置 |
| **fundamental_score** | 基本面分析师评分（来自Phase 2） |

### 6.3 风险调整

```python
def risk_adjustment(position: float, risk_score: float) -> float:
    """风险调整系数"""
    if risk_score > 0.7:
        return 0.5  # 高风险减半
    elif risk_score > 0.5:
        return 0.8
    return 1.0  # 正常
```

---

## 7. CLI接口

```bash
# 盘前执行：采集+计算+信号+仓位
python -m src.quantitative.cli run

# 仅采集数据
python -m src.quantitative.cli fetch

# 仅计算因子
python -m src.quantitative.cli calculate

# 生成仓位报告
python -m src.quantitative.cli report

# 管理股票池
python -m src.quantitative.cli pool --add 600519
python -m src.quantitative.cli pool --list
python -m src.quantitative.cli pool --remove 600519
```

---

## 8. 依赖包

```toml
# 新增依赖
dependencies = [
    ...
    # Phase 3
    "efinance>=0.4.0",        # 东方财富数据
    "talib-binary>=0.4.0",    # 技术分析指标 (需安装VC++环境)
    "sqlalchemy>=2.0",         # ORM
    "psycopg2-binary>=2.9",    # PostgreSQL驱动
]
```

---

## 9. 验收标准

- [ ] 多线程数据采集正常工作
- [ ] TA-Lib因子计算正确
- [ ] PostgreSQL存储完整
- [ ] 信号生成符合策略
- [ ] 仓位配比计算合理
- [ ] CLI命令可执行
- [ ] 单元测试覆盖核心逻辑

---

## 10. 后续扩展

| 阶段 | 功能 |
|------|------|
| 3.1 | 基础框架 + 因子计算 |
| 3.2 | 自定义因子策略配置 |
| 3.3 | FastAPI可视化报告 |
| 3.4 | 回测功能 |
