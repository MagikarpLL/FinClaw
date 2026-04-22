# FinClaw (财富助手)

## 语言 / Language
回复使用中文。

## 技术栈
- 语言：Python
- Agent框架：LangChain / LangGraph
- 数据库：SQLite
- 数据源：AKShare（默认）、TuShare（预留）

## 目录结构约定
```
src/                    # 源代码
├── agents/             # Agent 实现
├── services/           # 业务逻辑
├── tools/              # 工具函数
├── models/             # 数据模型
├── config/             # 配置文件
└── cli/                # CLI 入口

resources/              # 问卷配置文件（JSON/YAML，用户可编辑）
data/                   # SQLite 数据库文件、MD 存储
output/                 # 输出文件（配置建议等）
specs/                  # 需求清单
test/                   # 测试脚本
```

## 文件命名
- 模块文件：`snake_case.py`
- 类文件：`PascalCase.py`
- 配置文件：`*.yaml` / `*.json`
- 问卷资源：`resources/*.yaml`

## 开发命令
```bash
python -m src.cli.main start          # 画像测评
python -m src.cli.main plan           # 多Agent深度分析
python -m src.cli.main push           # 每日资讯推送
python -m src.cli.main list-profiles  # 查看画像列表
pytest test/                          # 运行测试
```

## 风格约定
- 保持简洁，优先 bullet points
- 回复控制在 4 行以内，除非用户要求详细
- 代码中避免不必要的注释
- 先读现有代码再写新代码，遵循既有风格
- 类型提示：必须使用 type hints

## 画像维度
| 维度 | 内容 |
|------|------|
| 性格 | 大五人格模型（开放性、责任心、外向性、宜人性、情绪稳定性） |
| 风险偏好 | 金融机构 KYC 问卷（约10题，5级量表） |
| 家庭实力 | 收入、资产、负债、家庭结构 |
| 理财经验 | 投资品种、年限、频率 |

## 输出机制
- 用户画像：分数等级 + 文字描述，双重输出
- 资产配置：结构化比例数字（存款/负债/理财），根据用户画像动态计算
- 存储方式：SQLite（快速检索）+ MD文件（人类可读）
- 推送：终端打印 / 文件输出，邮件模块预留接口

## 模块化约定
- 数据源、推送渠道、Agent 角色均设计为可插拔模块
- Phase 1 以单 Agent 为主，Phase 2 扩展多 Agent 架构

## 开发流程（Spec-Driven Development）
1. 用户先沟通需求
2. 将需求拆分为小任务，逐个确认
3. 需求清单统一放置于 `specs/` 目录
4. 按顺序逐个实现，实现一个确认一个

## MVP 验收标准（Phase 1）
CLI → 画像问卷 → 配置建议 → 本地保存

## 架构速查

**单命令流程**：`python -m src.cli.main <start|plan|push|list-profiles>`

**数据库**：SQLite 自动创建于 `data/finclaw.db`，首次使用时初始化

**Agent 架构**：
- `OrchestratorAgent` 统筹协调，调用 3 个子 Agent
- 子 Agent：`DepositAgent`、`DebtAgent`、`InvestmentAgent`
- 未来扩展：`FundamentalAgent`、`MarketTimingAgent`、`SentimentAgent`、`StockAgent`

**问卷配置**：`resources/questionnaires/*.yaml`，修改后自动生效
- `personality.yaml`（21题）、`risk_preference.yaml`（10题）、`family_strength.yaml`（11题）、`investment_exp.yaml`（11题）

## 约束
- 工作目录仅限 `finclaw/` 根目录
- 不访问 `example/` 目录下的内容
