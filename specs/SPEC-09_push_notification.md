# SPEC-09: 资讯推送机制

## 目标
实现每日资讯推送，支持文件输出，邮件模块预留接口。

## 推送内容

### 每日资讯报告
```markdown
# FinClaw 每日资讯报告
日期: 2024-01-01

## 市场概况
- 上证指数: 3100.0 (+0.5%)
- 市场情绪: 乐观 (0.70)

## 宏观数据
- GDP同比: 5.2%
- CPI同比: 0.3%
- PMI: 50.8

## 您的资产配置建议
根据当前市场环境，建议：
- 维持当前仓位
- 关注消费板块机会

## 风险提示
- 市场波动加大，注意控制仓位
```

## 接口设计

```python
# src/tools/push.py
class BasePusher(ABC):
    @abstractmethod
    def send(self, content: str, title: str = "FinClaw资讯") -> bool:
        pass

class FilePusher(BasePusher):
    """文件推送"""

class EmailPusher(BasePusher):
    """邮件推送（预留）"""

class PushService:
    def __init__(self):
        self.pushers: list[BasePusher] = []

    def add_pusher(self, pusher: BasePusher):
        self.pushers.append(pusher)

    def push(self, content: str, title: str = "FinClaw资讯"):
        for pusher in self.pushers:
            pusher.send(content, title)
```

## 验收标准
- [ ] FilePusher 实现
- [ ] 资讯报告生成正确
- [ ] 邮件推送接口预留
- [ ] CLI 命令可触发推送
