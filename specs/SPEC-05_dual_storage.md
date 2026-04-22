# SPEC-05: 双重存储（SQLite + MD文件）

## 目标
用户画像同时保存到 SQLite（快速检索）和 MD 文件（人类可读）。

## SQLite 存储

### 表结构
```sql
CREATE TABLE user_profiles (
    id TEXT PRIMARY KEY,
    name TEXT,
    created_at TEXT,
    updated_at TEXT
);

CREATE TABLE personality_results (
    id TEXT PRIMARY KEY,
    profile_id TEXT,
    openness REAL, conscientiousness REAL,
    extraversion REAL, agreeableness REAL,
    neuroticism REAL,
    openness_desc TEXT, conscientiousness_desc TEXT,
    extraversion_desc TEXT, agreeableness_desc TEXT,
    neuroticism_desc TEXT,
    FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
);

CREATE TABLE risk_preference_results (
    id TEXT PRIMARY KEY,
    profile_id TEXT,
    risk_tolerance REAL, risk_avoidance REAL,
    total_score REAL, level TEXT, description TEXT,
    FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
);

CREATE TABLE family_strength_results (
    id TEXT PRIMARY KEY,
    profile_id TEXT,
    monthly_income REAL, annual_income REAL,
    total_assets REAL, liquid_assets REAL,
    property_status INTEGER, total_debt REAL,
    monthly_expense REAL, debt_ratio INTEGER,
    family_size INTEGER, dependents INTEGER,
    age_stage INTEGER,
    FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
);

CREATE TABLE investment_exp_results (
    id TEXT PRIMARY KEY,
    profile_id TEXT,
    stock_exp INTEGER, fund_exp INTEGER,
    bond_exp INTEGER, bank_product_exp INTEGER,
    commodity_exp INTEGER, insurance_exp INTEGER,
    etf_exp INTEGER, total_years INTEGER,
    operation_freq INTEGER, current_products TEXT,
    knowledge_level INTEGER,
    FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
);

CREATE TABLE asset_allocations (
    id TEXT PRIMARY KEY,
    profile_id TEXT,
    savings_ratio REAL, debt_ratio REAL,
    investment_ratio REAL,
    stock_ratio REAL, fund_ratio REAL,
    bond_ratio REAL, cash_ratio REAL,
    recommendation TEXT, created_at TEXT,
    FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
);
```

### 存储接口
```python
# src/tools/storage.py
class ProfileStorage:
    def save(self, profile: UserProfile, results: ProfileResults, allocation: AssetAllocation):
        """保存完整画像到 SQLite"""

    def load(self, profile_id: str) -> Optional[dict]:
        """加载指定画像"""

    def list_profiles(self) -> list[dict]:
        """列出所有画像"""

    def save_markdown(self, profile: UserProfile, results: ProfileResults, allocation: AssetAllocation):
        """保存为 MD 文件"""
```

## MD 文件格式

```markdown
# 用户画像报告

## 基本信息
- ID: xxx
- 创建时间: 2024-01-01
- 更新时间: 2024-01-02

## 大五人格
| 维度 | 分数 | 等级 |
|------|------|------|
| 开放性 | 4.2 | 非常高 |
| ... | ... | ... |

## 风险偏好
- 风险等级: 进取型
- 总分: 3.5
- 说明: ...

## 家庭实力
- 月收入: xxx
- ...

## 理财经验
- ...

## 资产配置建议
| 类别 | 比例 |
|------|------|
| 存款 | 40% |
| ...
```

## 存储路径
- SQLite: `data/finclaw.db`
- MD 文件: `data/profiles/{profile_id}.md`

## 验收标准
- [ ] SQLite 表创建成功
- [ ] 数据可正确保存和读取
- [ ] MD 文件格式正确，可读性好
- [ ] 支持查询已有画像
