"""推送服务"""
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path
from typing import Any

from ..agents.fundamental_agent import FundamentalAgent
from ..agents.sentiment_agent import SentimentAgent


class BasePusher(ABC):
    @abstractmethod
    def send(self, content: str, title: str = "FinClaw资讯") -> bool:
        pass


class FilePusher(BasePusher):
    def __init__(self, output_dir: Path | None = None):
        if output_dir is None:
            output_dir = Path(__file__).parent.parent.parent / "output"
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def send(self, content: str, title: str = "FinClaw资讯") -> bool:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{title}.md"
        filepath = self.output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        print(f"已保存至: {filepath}")
        return True


class EmailPusher(BasePusher):
    def __init__(self, smtp_config: dict[str, Any] | None = None):
        self.smtp_config = smtp_config or {}
        self._enabled = bool(smtp_config and smtp_config.get("smtp_server"))

    def send(self, content: str, title: str = "FinClaw资讯") -> bool:
        if not self._enabled:
            print("邮件推送未配置SMTP服务，跳过邮件发送")
            return False

        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart

        try:
            server = self.smtp_config["smtp_server"]
            port = self.smtp_config.get("smtp_port", 587)
            username = self.smtp_config["username"]
            password = self.smtp_config["password"]
            to_addr = self.smtp_config.get("to_addr", username)

            msg = MIMEMultipart()
            msg["From"] = username
            msg["To"] = to_addr
            msg["Subject"] = title

            body = MIMEText(content, "markdown", "utf-8")
            msg.attach(body)

            with smtplib.SMTP(server, port) as s:
                s.starttls()
                s.login(username, password)
                s.send_message(msg)

            print(f"邮件已发送至: {to_addr}")
            return True
        except Exception as e:
            print(f"邮件发送失败: {e}")
            return False


class PushService:
    def __init__(self):
        self.pushers: list[BasePusher] = []
        self.fundamental_agent = FundamentalAgent()
        self.sentiment_agent = SentimentAgent()

    def add_pusher(self, pusher: BasePusher):
        self.pushers.append(pusher)

    def push(self, content: str, title: str = "FinClaw资讯"):
        for pusher in self.pushers:
            try:
                pusher.send(content, title)
            except NotImplementedError as e:
                print(f"跳过: {e}")

    def generate_daily_report(self, user_data: dict | None = None) -> str:
        fundamental_result = self.fundamental_agent.run(user_data or {})
        sentiment_result = self.sentiment_agent.run(user_data or {})

        market_env = fundamental_result.get("market_environment", {})
        sentiment = sentiment_result.get("sentiment", {})

        report = f"""# FinClaw 每日资讯报告

日期: {datetime.now().strftime('%Y-%m-%d')}

## 市场概况
- 市场环境: {market_env.get('environment', 'N/A')}
- 市场评分: {market_env.get('score', 0):.2f}
- GDP同比: {market_env.get('gdp_yoy', 0):.1f}%
- PMI: {market_env.get('pmi', 0):.1f}
- 1年期LPR: {market_env.get('lpr_1y', 0):.2f}%

## 市场情绪
- 情绪评分: {sentiment.get('score', 0):.2f}
- 情绪等级: {sentiment.get('level', 'N/A')}
- 正面新闻: {sentiment.get('positive_count', 0)}篇
- 负面新闻: {sentiment.get('negative_count', 0)}篇

## 交易建议
- 建议: {sentiment_result.get('trading_advice', {}).get('advice', 'N/A')}
- 操作: {sentiment_result.get('trading_advice', {}).get('action', 'N/A')}

## 投资建议
- 建议: {fundamental_result.get('investment_advice', {}).get('advice', 'N/A')}
- 调整: {fundamental_result.get('investment_advice', {}).get('investment_adjustment', 0):+.0%}
"""

        if user_data:
            report += f"""
## 您的资产配置
- 存款: {user_data.get('savings_ratio', 'N/A')}
- 投资: {user_data.get('investment_ratio', 'N/A')}
"""

        report += """
## 风险提示
- 市场有风险，投资需谨慎
- 请根据自身情况合理配置资产

---
*本报告由 FinClaw 财富助手自动生成*
"""
        return report
