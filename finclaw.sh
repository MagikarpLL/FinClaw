#!/bin/bash
# FinClaw 财富助手启动脚本

cd "$(dirname "$0")"
python -m src.cli.main "$@"
