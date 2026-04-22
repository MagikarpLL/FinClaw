# SPEC-03: 用户画像数据模型

## 目标
定义用户画像的数据结构，包括 Pydantic 模型和 SQLite 表结构。

## 数据结构

### UserProfile（用户画像主表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| created_at | datetime | 创建时间 |
| updated_at | datetime | 更新时间 |

### PersonalityResult（大五人格结果）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| profile_id | UUID | 外键 |
| openness | float | 开放性 1-5 |
| conscientiousness | float | 责任心 1-5 |
| extraversion | float | 外向性 1-5 |
| agreeableness | float | 宜人性 1-5 |
| neuroticism | float | 情绪稳定性 1-5 |
| openness_desc | str | 文字描述 |
| conscientiousness_desc | str | 文字描述 |
| extraversion_desc | str | 文字描述 |
| agreeableness_desc | str | 文字描述 |
| neuroticism_desc | str | 文字描述 |

### RiskPreferenceResult（风险偏好结果）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| profile_id | UUID | 外键 |
| risk_tolerance | float | 风险承受能力 1-5 |
| risk_avoidance | float | 风险回避态度 1-5 |
| total_score | float | 总分 |
| level | str | 等级（保守型/稳健型/平衡型/进取型/激进型） |
| description | str | 文字描述 |

### FamilyStrengthResult（家庭实力结果）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| profile_id | UUID | 外键 |
| monthly_income | float | 月收入 |
| annual_income | float | 年收入 |
| total_assets | float | 总资产（万元） |
| liquid_assets | float | 流动资产（万元） |
| property_status | int | 房产状况 |
| total_debt | float | 负债总额（万元） |
| monthly_expense | float | 月固定支出 |
| debt_ratio | int | 负债收入比等级 |
| family_size | int | 家庭人口 |
| dependents | int | 抚养/赡养人数 |
| age_stage | int | 年龄阶段 |

### InvestmentExpResult（理财经验结果）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| profile_id | UUID | 外键 |
| stock_exp | int | 股票经验等级 |
| fund_exp | int | 基金经验等级 |
| bond_exp | int | 债券经验等级 |
| bank_product_exp | int | 银行理财经验 |
| commodity_exp | int | 大宗商品经验 |
| insurance_exp | int | 保险理财经验 |
| etf_exp | int | ETF经验 |
| total_years | int | 总投资年限 |
| operation_freq | int | 操作频率 |
| current_products | str | 当前投资产品（JSON） |
| knowledge_level | int | 知识水平 |

### AssetAllocation（资产配置结果）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| profile_id | UUID | 外键 |
| savings_ratio | float | 存款比例 |
| debt_ratio | float | 负债比例 |
| investment_ratio | float | 投资比例 |
| stock_ratio | float | 股票/基金比例 |
| bond_ratio | float | 债券比例 |
| cash_ratio | float | 现金比例 |
| recommendation | str | 配置建议文本 |
| created_at | datetime | 创建时间 |

## 评分等级映射
```
1.0-1.5: 非常低/保守
1.5-2.5: 较低/保守型
2.5-3.5: 中等/平衡型
3.5-4.5: 较高/进取型
4.5-5.0: 非常高/激进型
```

## 文件结构
```
src/models/
├── __init__.py
├── profile.py        # UserProfile 主模型
├── personality.py    # 大五人格结果
├── risk_preference.py # 风险偏好结果
├── family_strength.py # 家庭实力结果
├── investment_exp.py  # 理财经验结果
└── asset_allocation.py # 资产配置结果
```

## 验收标准
- [ ] 所有 Pydantic 模型定义完成
- [ ] 模型可正确序列化/反序列化
- [ ] SQLite 表创建脚本可用
