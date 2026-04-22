"""股票/基金分析Agent"""
from typing import Any

from ..models.investment_exp import InvestmentExpResult
from ..tools.market_data import MarketDataTool
from .base import BaseAgent


class StockAgent(BaseAgent):
    """股票/基金分析师 - 负责股票和基金的分析推荐"""

    name = "股票/基金分析师"
    description = "根据市场行情和用户资质，推荐合适的股票或基金，提供具体的投资标的"

    def __init__(self):
        super().__init__()
        self.market_tool = MarketDataTool()

    def run(self, input_data: dict) -> dict[str, Any]:
        """执行股票/基金分析"""
        investment_exp = input_data.get("investment_exp", {})
        can_buy_stock = input_data.get("can_buy_stock", False)
        risk_level = input_data.get("risk_level", "平衡型")
        family_data = input_data.get("family_strength", {})

        # 获取市场数据
        index_data = self.market_tool.get_index_realtime()
        market_status = self._analyze_market_status(index_data)

        # 根据资质决定推荐类型
        if can_buy_stock and investment_exp.get("stock_exp", 0) >= 2:
            # 股票推荐
            stock_recommendations = self._get_stock_recommendations(risk_level, market_status)
            fund_recommendations = []
            recommendation_type = "stock"
        else:
            # 基金推荐
            stock_recommendations = []
            fund_recommendations = self._get_fund_recommendations(risk_level, market_status)
            recommendation_type = "fund"

        # 生成警告
        warnings = self._generate_warnings(investment_exp, can_buy_stock, market_status)

        # 综合评分
        overall_score = self._calculate_overall_score(market_status, investment_exp)

        return {
            "agent": self.name,
            "agent_role": "股票/基金分析师",
            "data_source": "akshare" if self.market_tool.available else "mock",
            "can_buy_stock": can_buy_stock,
            "recommendation_type": recommendation_type,
            "market_status": market_status,
            "stock_recommendations": stock_recommendations,
            "fund_recommendations": fund_recommendations,
            "warnings": warnings,
            "overall_score": overall_score,
        }

    def _analyze_market_status(self, index_data: list) -> dict[str, Any]:
        """分析市场状态"""
        if not index_data:
            return {
                "status": "未知",
                "trend": "震荡",
                "volatility": "中",
                "description": "暂无市场数据"
            }

        total_change = 0
        changes = []
        for idx in index_data:
            change = idx.get("涨跌幅", 0)
            if isinstance(change, (int, float)):
                total_change += change
                changes.append(change)

        avg_change = total_change / len(index_data) if index_data else 0

        # 波动性分析
        if changes:
            max_change = max(changes)
            min_change = min(changes)
            volatility = max_change - min_change
        else:
            volatility = 0

        # 判断状态
        if avg_change > 2:
            status = "强势"
            trend = "上涨"
        elif avg_change > 0.5:
            status = "偏强"
            trend = "小幅上涨"
        elif avg_change > -0.5:
            status = "震荡"
            trend = "震荡"
        elif avg_change > -2:
            status = "偏弱"
            trend = "小幅下跌"
        else:
            status = "弱势"
            trend = "下跌"

        if volatility > 5:
            volatility_desc = "高波动"
        elif volatility > 2:
            volatility_desc = "中波动"
        else:
            volatility_desc = "低波动"

        return {
            "status": status,
            "trend": trend,
            "volatility": volatility_desc,
            "avg_change": round(avg_change, 2),
            "description": f"主要指数{trend}，{volatility_desc}",
        }

    def _get_stock_recommendations(self, risk_level: str, market_status: dict) -> list[dict[str, Any]]:
        """获取股票推荐"""
        # 使用真实行情获取推荐
        raw_stocks = self.market_tool.get_stock_recommendations(risk_level, limit=5)

        recommendations = []
        for stock in raw_stocks:
            code = stock.get("代码", "")
            name = stock.get("名称", "")
            price = stock.get("最新价", stock.get("price", 0))
            change_pct = stock.get("涨跌幅", 0)
            pe = stock.get("市盈率-动态", stock.get("pe", 0))
            pb = stock.get("市净率", stock.get("pb", 0))
            dividend = stock.get("股息率", stock.get("dividend_yield", 0))

            # 估值评价
            if pe and pe > 0:
                if pe < 10:
                    valuation = "低估"
                    valuation_score = 1.0
                elif pe < 20:
                    valuation = "合理"
                    valuation_score = 0.7
                elif pe < 35:
                    valuation = "偏高"
                    valuation_score = 0.4
                else:
                    valuation = "高估"
                    valuation_score = 0.2
            else:
                valuation = "无法评价"
                valuation_score = 0.5

            # 风险评价
            if risk_level in ["保守型", "稳健型"]:
                if pe and pe < 15 and pb and pb < 2:
                    risk = "低"
                else:
                    risk = "中高"
            elif risk_level in ["平衡型"]:
                risk = "中"
            else:
                risk = "中高"

            # 成长性评价（基于涨跌幅）
            growth_score = max(0, change_pct / 10) if change_pct > 0 else min(0, change_pct / 5)
            if growth_score > 0.5:
                growth = "强劲"
            elif growth_score > 0.2:
                growth = "良好"
            elif growth_score > 0:
                growth = "平稳"
            else:
                growth = "较弱"

            recommendations.append({
                "code": code,
                "name": name,
                "type": "股票",
                "price": price,
                "change_pct": change_pct,
                "pe": pe if pe and pe > 0 else None,
                "pb": pb if pb and pb > 0 else None,
                "dividend_yield": dividend if dividend and dividend > 0 else None,
                "valuation": valuation,
                "valuation_score": valuation_score,
                "risk": risk,
                "growth": growth,
                "growth_score": round(growth_score, 2),
                "comprehensive_score": round((valuation_score + growth_score + 0.5) / 3, 2),
                "description": stock.get("description", f"{name}，PE {f'{pe:.1f}' if pe else 'N/A'}，PB {f'{pb:.1f}' if pb else 'N/A'}"),
                "suitability": self._get_suitability(risk_level, risk, valuation),
            })

        # 按综合评分排序
        recommendations.sort(key=lambda x: x["comprehensive_score"], reverse=True)

        return recommendations[:5]

    def _get_fund_recommendations(self, risk_level: str, market_status: dict) -> list[dict[str, Any]]:
        """获取基金推荐"""
        # 模拟基金推荐（实际应该调用基金数据接口）
        funds = self._get_mock_funds(risk_level)

        recommendations = []
        for fund in funds:
            # 风险等级匹配
            if risk_level in ["保守型", "稳健型"] and fund["risk_level"] not in ["低", "中低"]:
                continue
            if risk_level == "平衡型" and fund["risk_level"] not in ["低", "中低", "中"]:
                continue

            recommendations.append({
                "code": fund["code"],
                "name": fund["name"],
                "type": fund["type"],
                "risk_level": fund["risk_level"],
                "min_investment": fund.get("min_investment", 100),
                "description": fund["description"],
                "suitability": self._get_fund_suitability(risk_level, fund["risk_level"]),
            })

        return recommendations[:5]

    def _get_mock_funds(self, risk_level: str) -> list[dict]:
        """返回模拟基金数据"""
        return [
            {"code": "110020", "name": "易方达沪深300ETF联接", "type": "指数基金", "risk_level": "中低", "min_investment": 100, "description": "跟踪大盘指数，分散风险，适合长期投资"},
            {"code": "000001", "name": "华夏上证50ETF联接", "type": "指数基金", "risk_level": "中低", "min_investment": 100, "description": "跟踪蓝筹指数，稳定性高"},
            {"code": "001717", "name": "某某稳健债券基金", "type": "债券基金", "risk_level": "低", "min_investment": 100, "description": "纯债基金，波动小，风险低"},
            {"code": "000215", "name": "广发中证基建工程ETF联接", "type": "行业基金", "risk_level": "中高", "min_investment": 100, "description": "基建板块，政策受益"},
            {"code": "162703", "name": "广发纳斯达克100ETF联接", "type": "QDII基金", "risk_level": "高", "min_investment": 100, "description": "投资美国科技股，高波动高收益"},
        ]

    def _get_suitability(self, risk_level: str, stock_risk: str, valuation: str) -> str:
        """判断股票适合人群"""
        if stock_risk == "低" and valuation in ["低估", "合理"]:
            return f"适合{risk_level}及以上投资者"
        elif stock_risk == "中":
            return f"适合{risk_level}及以上投资者，注意波动"
        else:
            return f"适合进取型及以上投资者，高波动请谨慎"

    def _get_fund_suitability(self, risk_level: str, fund_risk: str) -> str:
        """判断基金适合人群"""
        risk_order = {"低": 0, "中低": 1, "中": 2, "中高": 3, "高": 4}
        if risk_order.get(fund_risk, 2) <= risk_order.get(risk_level.replace("型", ""), 2):
            return f"适合{risk_level}及以上投资者"
        return f"风险等级{fund_risk}，请评估是否适合"

    def _generate_warnings(self, investment_exp: dict, can_buy_stock: bool, market_status: dict) -> list[str]:
        """生成投资警告"""
        warnings = []
        exp = InvestmentExpResult(**investment_exp) if investment_exp else None

        if exp:
            if exp.total_years < 1:
                warnings.append("投资新手建议采用定投策略，避免择时")

            if exp.operation_freq >= 4:
                warnings.append("交易频率较高，注意控制交易成本")

        if can_buy_stock:
            warnings.append("股票投资风险较大，请充分了解后再入场")

            if market_status.get("trend") == "下跌":
                warnings.append("当前市场偏弱，注意控制仓位")
        else:
            warnings.append("股票投资经验不足，建议先从基金定投开始")

        if not warnings:
            warnings.append("市场有风险，投资需谨慎")

        return warnings

    def _calculate_overall_score(self, market_status: dict, investment_exp: dict) -> dict[str, Any]:
        """计算综合评分"""
        exp = InvestmentExpResult(**investment_exp) if investment_exp else None

        # 市场评分
        trend = market_status.get("trend", "震荡")
        if trend in ["上涨", "强势"]:
            market_score = 0.7
        elif trend in ["小幅上涨"]:
            market_score = 0.6
        elif trend == "震荡":
            market_score = 0.5
        elif trend in ["小幅下跌"]:
            market_score = 0.4
        else:
            market_score = 0.3

        # 经验评分
        if exp:
            if exp.total_years >= 5:
                exp_score = 1.0
            elif exp.total_years >= 3:
                exp_score = 0.8
            elif exp.total_years >= 1:
                exp_score = 0.6
            else:
                exp_score = 0.4
        else:
            exp_score = 0.5

        overall = market_score * 0.4 + exp_score * 0.6

        return {
            "overall": round(overall, 2),
            "market_score": round(market_score, 2),
            "experience_score": round(exp_score, 2),
        }
