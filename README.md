# FinClaw 财富助手

个人财富规划助手，基于用户画像 + 多 Agent 系统提供资产配置建议。

## 快速开始

### 1. 安装依赖

```bash
pip install -e .
```

### 2. 运行程序

**双击 `finclaw.bat`** — 弹出菜单式界面，选择功能运行。

或直接用命令行：

```bash
# 画像测评
python -m src.cli.main start

# 多Agent深度分析（需要先有画像）
python -m src.cli.main plan

# 每日资讯推送
python -m src.cli.main push

# 查看已保存画像
python -m src.cli.main list-profiles

# 运行测试
pytest test/ -v
```

## 功能说明

| 命令 | 说明 |
|------|------|
| `start` | 完成 52 道测评问卷，输出画像评分 + 资产配置建议 |
| `plan` | 基于已有画像，调用多 Agent 系统生成完整财富规划 |
| `push` | 生成每日市场资讯报告（市场概况、情绪分析、投资建议） |
| `list-profiles` | 列出已保存的用户画像 |

## 项目结构

```
finclaw/
├── finclaw.bat              # Windows 启动器（双击运行）
├── finclaw.sh               # Linux/Mac 启动器
├── src/
│   ├── agents/             # 多 Agent 系统
│   ├── cli/main.py          # CLI 入口
│   ├── models/              # 数据模型
│   ├── services/            # 业务服务
│   └── tools/              # 工具（存储/计算/行情/推送）
├── resources/
│   └── questionnaires/      # 4 份问卷配置（可编辑）
├── data/                   # SQLite + MD 存储
├── output/                 # 资讯报告输出
└── test/                  # pytest 测试（34 个测试）
```

## 数据存储

- SQLite：`data/finclaw.db`
- 画像报告：`data/profiles/*.md`
- 资讯报告：`output/*.md`

## 问卷自定义

修改 `resources/questionnaires/` 下的 YAML 文件即可自定义问卷问题。
