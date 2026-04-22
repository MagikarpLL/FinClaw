# SPEC-01: 项目初始化

## 目标
创建项目骨架，包括目录结构、依赖管理、CLI 入口。

## 目录结构
```
src/
├── cli/
│   └── main.py           # CLI 入口
├── services/             # Phase 1 空目录，预留
├── tools/                # Phase 1 空目录，预留
├── models/               # Phase 1 空目录，预留
└── config/               # Phase 1 空目录，预留

resources/questionnaires/ # 问卷配置目录
data/                     # 数据存储目录
output/                   # 输出目录
test/                     # 测试目录
```

## 文件内容

### pyproject.toml
```toml
[project]
name = "finclaw"
version = "0.1.0"
description = "个人财富规划助手"
requires-python = ">=3.10"
dependencies = [
    "click>=8.0",
    "pydantic>=2.0",
    "pyyaml>=6.0",
    "akshare>=1.14.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "ruff>=0.4.0",
]
```

### src/cli/main.py
- 使用 click 框架
- 入口命令：`finclaw` 或 `python -m src.cli.main`
- 显示欢迎信息，输出"FinClaw 财富助手"

### src/__init__.py, src/cli/__init__.py
- 空文件，包标记

## 验收标准
- [ ] 目录结构创建完成
- [ ] `python -m src.cli.main` 可运行，输出欢迎信息
- [ ] `pip install -e .` 可安装包
