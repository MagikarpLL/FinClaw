# SPEC-02: 问卷配置系统

## 目标
在 `resources/questionnaires/` 下创建画像问卷 YAML 文件，支持动态加载和用户自定义编辑。

## 问卷结构

每份问卷 YAML 包含：
```yaml
id: string           # 唯一标识
name: string        # 问卷名称
description: string # 问卷说明
dimensions:         # 评估维度列表
  - id: string
    name: string
    description: string
questions:          # 问题列表
  - id: string
    dimension_id: string      # 所属维度
    text: string              # 问题文本
    type: choice | number | text  # 问题类型
    options:                 # 选项（choice类型）
      - value: int           # 选项值（1-5）
        label: string        # 选项标签
    required: bool           # 是否必答
    weight: float            # 权重（默认1.0）
```

## 文件列表

### personality.yaml - 大五人格问卷
- 维度：开放性、责任心、外向性、宜人性、情绪稳定性
- 每维度 4-5 题，共约 20 题
- 5 级量表

### risk_preference.yaml - 风险偏好问卷
- 维度：风险承受能力、风险回避态度
- 约 10 题
- 5 级量表

### family_strength.yaml - 家庭实力问卷
- 维度：收入水平、资产规模、负债情况、家庭结构
- 数值输入题（如：月收入、家庭总资产、负债总额）
- 结构化数据

### investment_exp.yaml - 理财经验问卷
- 维度：投资品种、投资年限、投资频率
- 选项题 + 数值题
- 如：是否炒股、是否买过基金、理财年限等

## 加载接口

```python
# src/services/questionnaire_loader.py
from pathlib import Path
import yaml
from typing import List

def load_questionnaire(name: str) -> dict:
    """加载指定问卷"""
    path = Path("resources/questionnaires") / f"{name}.yaml"
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def load_all_questionnaires() -> List[dict]:
    """加载所有问卷"""
    ...

def validate_questionnaire(data: dict) -> bool:
    """验证问卷结构"""
    ...
```

## 验收标准
- [ ] 四份问卷 YAML 文件创建完成
- [ ] `load_questionnaire()` 可正确加载任意问卷
- [ ] 用户修改 YAML 后重新加载生效
- [ ] 问卷结构有清晰的字段注释
