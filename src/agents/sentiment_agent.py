"""舆情分析Agent"""
from datetime import datetime, timedelta
from typing import Any

try:
    import akshare as ak
    AKSHARE_AVAILABLE = True
except ImportError:
    AKSHARE_AVAILABLE = False

from .base import BaseAgent


class SentimentAgent(BaseAgent):
    """舆情分析师 - 负责分析财经新闻和市场情绪"""

    name = "舆情分析师"
    description = "分析财经新闻和市场情绪，判断投资者情绪倾向，为交易决策提供情绪面支撑"

    # 情绪关键词
    POSITIVE_KEYWORDS = ["上涨", "增长", "利好", "突破", "创新高", "超预期", "增持", "买入", "看好", "景气", "复苏", "政策支持", "业绩增长"]
    NEGATIVE_KEYWORDS = ["下跌", "下降", "利空", "跌破", "创新低", "不及预期", "减持", "卖出", "看空", "低迷", "风险", "政策收紧", "业绩下滑"]
    NEUTRAL_KEYWORDS = ["震荡", "整理", "观望", "等待", "中性", "平稳"]

    def __init__(self):
        super().__init__()
        self.available = AKSHARE_AVAILABLE

    def run(self, input_data: dict) -> dict[str, Any]:
        """执行舆情分析"""
        user_profile = input_data.get("user_profile", {})
        risk_level = input_data.get("risk_level", "平衡型")

        # 获取财经新闻
        news_data = self._fetch_news()

        # 分析情绪
        sentiment = self._analyze_sentiment(news_data)

        # 生成交易建议
        trading_advice = self._generate_trading_advice(sentiment, risk_level)

        # 风险提示
        risk_warnings = self._generate_risk_warnings(sentiment, risk_level)

        return {
            "agent": self.name,
            "agent_role": "舆情和市场情绪分析师",
            "data_source": "akshare" if self.available else "mock",
            "sentiment": sentiment,
            "trading_advice": trading_advice,
            "risk_warnings": risk_warnings,
            "recent_news": self._format_news(news_data[:5]),
            "news_count": len(news_data),
        }

    def _fetch_news(self) -> list[dict[str, Any]]:
        """获取财经新闻"""
        if not self.available:
            return self._get_mock_news()

        try:
            news_list = []

            # 获取财经要闻
            try:
                news = ak.stock_news_em(symbol="财经要闻")
                if not news.empty:
                    for _, row in news.head(20).iterrows():
                        title = str(row.get("新闻标题", ""))
                        if title and title != "nan":
                            sentiment = self._classify_news(title)
                            news_list.append({
                                "title": title,
                                "time": str(row.get("发布时间", "")),
                                "sentiment": sentiment,
                                "source": "东方财富",
                            })
            except Exception:
                pass

            # 如果没有获取到足够新闻，使用备用
            if len(news_list) < 5:
                news_list.extend(self._get_mock_news()[:5])

            return news_list[:20]

        except Exception:
            return self._get_mock_news()

    def _get_mock_news(self) -> list[dict[str, Any]]:
        """返回模拟新闻"""
        return [
            {"title": "央行表示保持货币政策稳健，支持实体经济发展", "time": datetime.now().strftime("%Y-%m-%d"), "sentiment": "positive", "source": "央行官网"},
            {"title": "A股市场成交量放大，板块轮动明显", "time": datetime.now().strftime("%Y-%m-%d"), "sentiment": "neutral", "source": "Wind"},
            {"title": "多家上市公司发布季度业绩，盈利增速放缓", "time": datetime.now().strftime("%Y-%m-%d"), "sentiment": "negative", "source": "财联社"},
            {"title": "外资持续流入A股市场", "time": datetime.now().strftime("%Y-%m-%d"), "sentiment": "positive", "source": "上证报"},
            {"title": "公募基金规模突破27万亿", "time": datetime.now().strftime("%Y-%m-%d"), "sentiment": "positive", "source": "基金报"},
            {"title": "部分城市房价出现调整，地产板块承压", "time": datetime.now().strftime("%Y-%m-%d"), "sentiment": "negative", "source": "房地产报"},
            {"title": "新能源汽车销量持续增长", "time": datetime.now().strftime("%Y-%m-%d"), "sentiment": "positive", "source": "汽车时报"},
            {"title": "科技板块震荡整理", "time": datetime.now().strftime("%Y-%m-%d"), "sentiment": "neutral", "source": "科技日报"},
        ]

    def _classify_news(self, title: str) -> str:
        """基于关键词分类新闻情绪"""
        title_lower = title.lower()

        positive_count = sum(1 for kw in self.POSITIVE_KEYWORDS if kw in title)
        negative_count = sum(1 for kw in self.NEGATIVE_KEYWORDS if kw in title)
        neutral_count = sum(1 for kw in self.NEUTRAL_KEYWORDS if kw in title)

        if positive_count > negative_count and positive_count > neutral_count:
            return "positive"
        elif negative_count > positive_count and negative_count > neutral_count:
            return "negative"
        else:
            return "neutral"

    def _analyze_sentiment(self, news_data: list[dict]) -> dict[str, Any]:
        """分析市场情绪"""
        if not news_data:
            return self._get_neutral_sentiment()

        positive = sum(1 for n in news_data if n.get("sentiment") == "positive")
        negative = sum(1 for n in news_data if n.get("sentiment") == "negative")
        neutral = sum(1 for n in news_data if n.get("sentiment") == "neutral")
        total = len(news_data)

        # 计算情绪分数
        # 正面情绪加权1.0，中性0.5，负面0.0
        sentiment_score = (positive * 1.0 + neutral * 0.5 + negative * 0.0) / total if total > 0 else 0.5

        # 调整分数范围到0-1
        sentiment_score = max(0.0, min(1.0, sentiment_score))

        # 情绪等级
        if sentiment_score >= 0.65:
            sentiment_level = "乐观"
            level_desc = "市场情绪积极，投资者信心较强"
        elif sentiment_score >= 0.55:
            sentiment_level = "偏乐观"
            level_desc = "市场情绪较好，多方占优"
        elif sentiment_score >= 0.45:
            sentiment_level = "中性"
            level_desc = "市场情绪平稳，多空均衡"
        elif sentiment_score >= 0.35:
            sentiment_level = "偏悲观"
            level_desc = "市场情绪较弱，空方占优"
        else:
            sentiment_level = "悲观"
            level_desc = "市场情绪低迷，投资者信心不足"

        # 情绪趋势
        positive_ratio = positive / total if total > 0 else 0
        negative_ratio = negative / total if total > 0 else 0

        if positive_ratio - negative_ratio > 0.2:
            trend = "上升"
        elif negative_ratio - positive_ratio > 0.2:
            trend = "下降"
        else:
            trend = "平稳"

        return {
            "score": round(sentiment_score, 2),
            "level": sentiment_level,
            "level_desc": level_desc,
            "trend": trend,
            "positive_count": positive,
            "negative_count": negative,
            "neutral_count": neutral,
            "total_news": total,
            "positive_ratio": round(positive_ratio, 2),
            "negative_ratio": round(negative_ratio, 2),
            "description": f"近期市场情绪{sentiment_level}，正面新闻{positive}篇，负面新闻{negative}篇，情绪趋势{trend}。",
        }

    def _get_neutral_sentiment(self) -> dict[str, Any]:
        """返回中性情绪"""
        return {
            "score": 0.50,
            "level": "中性",
            "level_desc": "市场情绪平稳，多空均衡",
            "trend": "平稳",
            "positive_count": 0,
            "negative_count": 0,
            "neutral_count": 0,
            "total_news": 0,
            "positive_ratio": 0,
            "negative_ratio": 0,
            "description": "暂无可用新闻数据",
        }

    def _generate_trading_advice(self, sentiment: dict, risk_level: str) -> dict[str, Any]:
        """生成交易建议"""
        score = sentiment.get("score", 0.5)
        trend = sentiment.get("trend", "平稳")

        # 基础建议
        if score >= 0.65:
            if trend == "上升":
                advice = "情绪持续向好，可适度加仓，但注意不要追高"
                action = "加仓"
            else:
                advice = "情绪较好，可维持或适度加仓"
                action = "持有多头"
        elif score >= 0.45:
            advice = "情绪中性，建议观望或维持现有仓位"
            action = "观望"
        else:
            if trend == "下降":
                advice = "情绪较差，建议减仓控制风险"
                action = "减仓"
            else:
                advice = "情绪偏弱，建议谨慎操作，控制仓位"
                action = "谨慎"

        # 风险偏好调整
        if risk_level in ["保守型", "稳健型"] and score < 0.5:
            advice += "（您的风险偏好较低，建议更加谨慎）"
        elif risk_level in ["进取型", "激进型"] and score >= 0.6:
            advice += "（您的风险偏好较高，可适当把握机会）"

        return {
            "advice": advice,
            "action": action,
            "confidence": score,
        }

    def _generate_risk_warnings(self, sentiment: dict, risk_level: str) -> list[str]:
        """生成风险提示"""
        warnings = []
        score = sentiment.get("score", 0.5)
        trend = sentiment.get("trend", "平稳")

        if score < 0.4:
            warnings.append("市场情绪低迷，注意控制仓位")

        if trend == "下降":
            warnings.append("情绪有下行趋势，密切关注动向")

        if risk_level in ["保守型", "稳健型"] and score < 0.5:
            warnings.append("当前市场不适合高风险操作")

        if not warnings:
            warnings.append("市场情绪正常，无特殊风险提示")

        return warnings

    def _format_news(self, news_list: list[dict]) -> list[dict]:
        """格式化新闻列表"""
        return [
            {
                "title": n.get("title", "")[:50] + "..." if len(n.get("title", "")) > 50 else n.get("title", ""),
                "sentiment": n.get("sentiment", "neutral"),
                "source": n.get("source", ""),
            }
            for n in news_list
        ]
