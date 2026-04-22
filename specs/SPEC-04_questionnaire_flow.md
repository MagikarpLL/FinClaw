# SPEC-04: 画像问卷流程

## 目标
实现 CLI 交互问答、答案采集、评分计算。

## 流程

```
1. 欢迎界面
   - 显示欢迎信息
   - 询问是否开始测评（或加载已有画像）

2. 画像问卷（按顺序）
   a. 大五人格问卷（21题）
   b. 风险偏好问卷（10题）
   c. 家庭实力问卷（11题）
   d. 理财经验问卷（10题）

3. 评分计算
   - 按维度加权平均
   - 映射到等级和描述

4. 结果展示
   - 每个维度显示分数 + 等级 + 描述
```

## CLI 交互

```python
# src/services/profile_service.py
class ProfileService:
    def __init__(self):
        self.current_profile = UserProfile()

    def run_questionnaire(self, name: str) -> dict:
        """运行指定问卷，返回答案字典"""

    def calculate_scores(self, answers: dict) -> ProfileResults:
        """根据答案计算各项分数"""

    def display_results(self, results: ProfileResults):
        """显示测评结果"""
```

## 问题类型处理

### choice 类型
- 显示选项列表
- 接收用户输入（数字1-5）
- 验证输入范围

### number 类型
- 显示输入提示和单位
- 接收数值输入
- 验证数值范围

## 验收标准
- [ ] CLI 可引导用户完成所有问卷
- [ ] 输入验证正确
- [ ] 评分计算正确
- [ ] 结果正确展示
