"""Phase 2 多Agent系统测试"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from src.agents.fundamental_agent import FundamentalAgent
from src.agents.sentiment_agent import SentimentAgent
from src.agents.market_timing_agent import MarketTimingAgent
from src.agents.stock_agent import StockAgent
from src.agents.deposit_agent import DepositAgent
from src.agents.debt_agent import DebtAgent
from src.agents.investment_agent import InvestmentAgent
from src.agents.orchestrator import OrchestratorAgent


class TestSentimentAgent:
    def test_run(self):
        agent = SentimentAgent()
        result = agent.run({})

        assert result["agent"] == "舆情分析师"
        assert "sentiment" in result
        assert "trading_advice" in result
        assert "recent_news" in result

        sentiment = result["sentiment"]
        assert 0 <= sentiment["score"] <= 1
        assert sentiment["level"] in ["乐观", "中性", "悲观"]

    def test_sentiment_score_calculation(self):
        agent = SentimentAgent()
        news = [
            {"title": "利好", "sentiment": "positive"},
            {"title": "利好", "sentiment": "positive"},
            {"title": "中性", "sentiment": "neutral"},
            {"title": "利空", "sentiment": "negative"},
            {"title": "利空", "sentiment": "negative"},
        ]
        sentiment = agent._analyze_sentiment(news)
        assert sentiment["score"] <= 0.5


class TestFundamentalAgent:
    def test_run_with_family_data(self):
        agent = FundamentalAgent()
        result = agent.run({
            "family_strength": {
                "monthly_income": 20000,
                "total_assets": 100,
                "total_debt": 20,
                "monthly_expense": 8000,
                "debt_ratio": 3,
                "family_size": 3,
                "dependents": 1,
                "age_stage": 3,
            }
        })

        assert result["agent"] == "基本面分析师"
        assert "market_environment" in result
        assert "investment_advice" in result

    def test_market_environment_analysis(self):
        agent = FundamentalAgent()
        macro = {"gdp_yoy": 5.5, "pmi": 51.0, "lpr_1y": 3.4, "analysis": "test"}
        index = {"price": 3100}
        env = agent._analyze_market_environment(macro, index)
        assert env["environment"] in ["良好", "一般", "较弱"]
        assert 0 <= env["score"] <= 1


class TestMarketTimingAgent:
    def test_run(self):
        agent = MarketTimingAgent()
        result = agent.run({
            "fundamental": {"market_environment": {"score": 0.6}},
            "sentiment": {"sentiment": {"score": 0.7}},
            "risk_level": "进取型",
        })

        assert result["agent"] == "市场时机分析师"
        assert "timing_score" in result
        assert "position_advice" in result

    def test_position_by_risk_level(self):
        agent = MarketTimingAgent()

        result_conservative = agent.run({
            "fundamental": {"market_environment": {"score": 0.5}},
            "sentiment": {"sentiment": {"score": 0.5}},
            "risk_level": "保守型",
        })
        result_aggressive = agent.run({
            "fundamental": {"market_environment": {"score": 0.5}},
            "sentiment": {"sentiment": {"score": 0.5}},
            "risk_level": "激进型",
        })

        pos_conservative = result_conservative["position_advice"]["recommended_position"]
        pos_aggressive = result_aggressive["position_advice"]["recommended_position"]
        assert pos_conservative <= pos_aggressive


class TestStockAgent:
    def test_run_with_stock_permission(self):
        agent = StockAgent()
        result = agent.run({
            "investment_exp": {"stock_exp": 3, "fund_exp": 4, "total_years": 5, "operation_freq": 2},
            "can_buy_stock": True,
            "risk_level": "进取型",
        })

        assert result["agent"] == "股票/基金分析师"
        assert result["can_buy_stock"] is True
        assert len(result["stock_recommendations"]) > 0

    def test_run_without_stock_permission(self):
        agent = StockAgent()
        result = agent.run({
            "investment_exp": {"stock_exp": 0, "fund_exp": 0, "total_years": 0},
            "can_buy_stock": False,
            "risk_level": "保守型",
        })

        assert result["can_buy_stock"] is False
        for rec in result["fund_recommendations"]:
            assert rec["type"] in ["指数基金", "混合基金", "债券基金", "ETF"]


class TestDepositAgent:
    def test_run(self):
        agent = DepositAgent()
        result = agent.run({
            "family_strength": {
                "monthly_income": 20000,
                "total_assets": 100,
                "liquid_assets": 30,
                "total_debt": 20,
                "monthly_expense": 8000,
                "debt_ratio": 3,
                "family_size": 3,
                "dependents": 1,
                "age_stage": 3,
            },
            "personality": {
                "openness": 3.0, "conscientiousness": 3.0,
                "extraversion": 3.0, "agreeableness": 3.0, "neuroticism": 4.5,
            },
            "investment_ratio": 0.5,
        })

        assert result["agent"] == "存款规划Agent"
        assert "recommended_savings_ratio" in result
        assert "deposit_types" in result

    def test_savings_ratio_with_anxious_personality(self):
        agent = DepositAgent()
        result = agent.run({
            "family_strength": {
                "monthly_income": 10000, "total_assets": 30, "liquid_assets": 10,
                "total_debt": 5, "monthly_expense": 5000, "debt_ratio": 3,
                "family_size": 2, "dependents": 0, "age_stage": 2,
            },
            "personality": {
                "openness": 3.0, "conscientiousness": 3.0,
                "extraversion": 3.0, "agreeableness": 3.0, "neuroticism": 4.8,
            },
            "investment_ratio": 0.5,
        })
        ratio_str = result["recommended_savings_ratio"].replace("%", "")
        ratio = float(ratio_str) / 100
        assert ratio >= 0.3


class TestDebtAgent:
    def test_run(self):
        agent = DebtAgent()
        result = agent.run({
            "family_strength": {
                "monthly_income": 20000,
                "total_assets": 100,
                "total_debt": 20,
                "monthly_expense": 8000,
                "debt_ratio": 3,
                "family_size": 3,
                "dependents": 1,
                "age_stage": 3,
            }
        })

        assert result["agent"] == "负债规划Agent"
        assert "current_debt" in result
        assert "repayment_strategy" in result

    def test_high_debt_analysis(self):
        agent = DebtAgent()
        result = agent.run({
            "family_strength": {
                "monthly_income": 10000, "total_assets": 50,
                "total_debt": 80, "monthly_expense": 8000,
                "debt_ratio": 1, "family_size": 3, "dependents": 2, "age_stage": 3,
            }
        })
        assert result["current_debt"]["risk"] in ["高", "中高"]


class TestInvestmentAgent:
    def test_run(self):
        agent = InvestmentAgent()
        result = agent.run({
            "user_profile": {},
            "family_strength": {
                "monthly_income": 20000, "total_assets": 100, "liquid_assets": 30,
                "total_debt": 20, "monthly_expense": 8000, "debt_ratio": 3,
                "family_size": 3, "dependents": 1, "age_stage": 3,
            },
            "investment_exp": {
                "stock_exp": 3, "fund_exp": 4, "bond_exp": 2,
                "total_years": 5, "operation_freq": 2,
            },
            "risk_level": "进取型",
            "can_buy_stock": True,
        })

        assert result["agent"] == "投资理财总监"
        assert "analyst_reports" in result
        assert "investment_advice" in result


class TestOrchestratorAgent:
    def test_run(self):
        agent = OrchestratorAgent()
        result = agent.run({
            "profile_id": "test-001",
            "personality": {
                "openness": 4.0, "conscientiousness": 3.5,
                "extraversion": 3.0, "agreeableness": 4.0, "neuroticism": 2.5,
            },
            "risk_level": "进取型",
            "family_strength": {
                "monthly_income": 20000, "annual_income": 240000,
                "total_assets": 100, "liquid_assets": 30,
                "property_status": 2, "total_debt": 20,
                "monthly_expense": 8000, "debt_ratio": 3,
                "family_size": 3, "dependents": 1, "age_stage": 3,
            },
            "investment_exp": {
                "stock_exp": 3, "fund_exp": 4, "bond_exp": 2,
                "total_years": 5, "operation_freq": 2,
            },
            "investment_ratio": 0.60,
            "can_buy_stock": True,
        })

        assert result["agent"] == "家庭财富规划首席分析师"
        assert "deposit_plan" in result
        assert "debt_plan" in result
        assert "investment_plan" in result
        assert "overall_plan" in result

    def test_orchestrator_with_low_experience(self):
        agent = OrchestratorAgent()
        result = agent.run({
            "profile_id": "test-002",
            "personality": {
                "openness": 3.0, "conscientiousness": 3.0,
                "extraversion": 3.0, "agreeableness": 3.0, "neuroticism": 3.0,
            },
            "risk_level": "保守型",
            "family_strength": {
                "monthly_income": 10000, "annual_income": 120000,
                "total_assets": 30, "liquid_assets": 10,
                "property_status": 0, "total_debt": 10,
                "monthly_expense": 5000, "debt_ratio": 3,
                "family_size": 2, "dependents": 0, "age_stage": 2,
            },
            "investment_exp": {
                "stock_exp": 0, "fund_exp": 0, "bond_exp": 0,
                "total_years": 0, "operation_freq": 1,
            },
            "investment_ratio": 0.40,
            "can_buy_stock": False,
        })

        invest_plan = result["investment_plan"]
        stock_report = invest_plan.get("analyst_reports", {}).get("stock", {})
        assert stock_report.get("can_buy_stock") is False


class TestPushService:
    def test_generate_daily_report(self):
        from src.tools.push import PushService, FilePusher

        service = PushService()
        report = service.generate_daily_report()

        assert "FinClaw" in report
        assert "市场" in report or "情绪" in report

    def test_file_pusher(self):
        from src.tools.push import FilePusher
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmpdir:
            pusher = FilePusher(Path(tmpdir))
            success = pusher.send("# Test Report", "Test Title")
            assert success
            files = list(Path(tmpdir).glob("*.md"))
            assert len(files) == 1


class TestPhase2EndToEnd:
    def test_multi_agent_workflow(self):
        agent = OrchestratorAgent()
        result = agent.run({
            "profile_id": "e2e-test",
            "personality": {
                "openness": 3.5, "conscientiousness": 4.0,
                "extraversion": 3.0, "agreeableness": 3.5, "neuroticism": 2.5,
            },
            "risk_level": "平衡型",
            "family_strength": {
                "monthly_income": 30000, "annual_income": 360000,
                "total_assets": 200, "liquid_assets": 50,
                "property_status": 2, "total_debt": 50,
                "monthly_expense": 12000, "debt_ratio": 3,
                "family_size": 4, "dependents": 2, "age_stage": 3,
            },
            "investment_exp": {
                "stock_exp": 2, "fund_exp": 3, "bond_exp": 1,
                "total_years": 3, "operation_freq": 2,
            },
            "investment_ratio": 0.50,
            "can_buy_stock": True,
        })

        overall = result["overall_plan"]
        assert "summary" in overall
        assert "asset_allocation" in overall
        assert "action_items" in overall
        assert len(overall["action_items"]) > 0
