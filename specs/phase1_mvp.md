# Phase 1 MVP 验收标准

**用户故事**：作为用户，我运行 CLI 工具，完成画像问卷，获取资产配置建议，所有数据保存到本地。

## 核心流程
1. 用户运行 `python -m src.cli.main`
2. 系统引导用户完成画像问卷（性格/风险偏好/家庭实力/理财经验）
3. 系统计算画像评分，输出分数等级 + 文字描述
4. 系统根据画像计算资产配置比例（存款/负债/理财）
5. 系统保存用户画像（SQLite + MD）到 `data/`
6. 系统输出配置建议到终端 + `output/`

## 目录结构
```
finclaw/
├── src/
│   ├── cli/
│   │   └── main.py           # CLI 入口
│   ├── agents/               # Phase 2
│   ├── services/             # 业务逻辑
│   │   └── profile.py        # 画像服务
│   ├── tools/                # 工具函数
│   │   ├── storage.py        # 存储工具
│   │   └── calculator.py     # 配置计算
│   ├── models/               # 数据模型
│   │   └── profile.py        # 画像模型
│   └── config/               # 配置
├── resources/                 # 问卷配置
│   └── questionnaires/
│       ├── personality.yaml   # 大五人格问卷
│       ├── risk_preference.yaml # 风险偏好问卷
│       ├── family_strength.yaml  # 家庭实力问卷
│       └── investment_exp.yaml   # 理财经验问卷
├── data/                     # SQLite + MD 存储
├── output/                    # 输出文件
├── specs/                    # 需求清单
└── test/                     # 测试脚本
```

## 技术要求
- Python 3.10+
- Pydantic（数据验证）
- SQLite3（内置）
- PyYAML（问卷配置）
- click 或 argparse（CLI）
- type hints 全覆盖
