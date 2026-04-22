"""Phase 1 端到端测试"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from src.services.profile_service import ProfileService
from src.services.questionnaire_loader import get_questionnaire_names, load_questionnaire
from src.models.profile import UserProfile


def _mock_answers(questionnaire_name: str) -> dict:
    q_data = load_questionnaire(questionnaire_name)
    answers = {}
    for question in q_data["questions"]:
        if question["type"] == "choice":
            answers[question["id"]] = 3
        elif question["type"] == "number":
            if "income" in question["id"]:
                answers[question["id"]] = 20000 if "monthly" in question["id"] else 240000
            elif "asset" in question["id"]:
                answers[question["id"]] = 100 if "fs_asset_1" in question["id"] else 30
            elif "debt" in question["id"]:
                answers[question["id"]] = 20 if "fs_debt_1" in question["id"] else 8000
            elif "family" in question["id"]:
                answers[question["id"]] = 3 if "fs_family_1" in question["id"] else 1
            elif "years" in question["id"]:
                answers[question["id"]] = 5
            else:
                answers[question["id"]] = 5000
    return answers


class TestQuestionnaireLoader:
    def test_get_questionnaire_names(self):
        names = get_questionnaire_names()
        assert len(names) == 4
        assert "personality" in names
        assert "risk_preference" in names
        assert "family_strength" in names
        assert "investment_exp" in names

    def test_load_personality_questionnaire(self):
        q = load_questionnaire("personality")
        assert q["id"] == "personality"
        assert len(q["questions"]) == 21
        assert len(q["dimensions"]) == 5

    def test_load_risk_preference_questionnaire(self):
        q = load_questionnaire("risk_preference")
        assert q["id"] == "risk_preference"
        assert len(q["questions"]) == 10

    def test_load_family_strength_questionnaire(self):
        q = load_questionnaire("family_strength")
        assert q["id"] == "family_strength"
        assert len(q["questions"]) == 11

    def test_load_investment_exp_questionnaire(self):
        q = load_questionnaire("investment_exp")
        assert q["id"] == "investment_exp"
        assert len(q["questions"]) == 11

    def test_load_nonexistent_questionnaire(self):
        with pytest.raises(FileNotFoundError):
            load_questionnaire("nonexistent")


class TestProfileModels:
    def test_personality_result(self):
        from src.models.personality import PersonalityResult, get_personality_level
        model = PersonalityResult(
            openness=4.2, conscientiousness=3.5,
            extraversion=2.8, agreeableness=3.9, neuroticism=2.1
        )
        model.calculate()
        assert model.openness_desc == "非常高"
        assert model.conscientiousness_desc == "较高"

    def test_risk_preference_result(self):
        from src.models.risk_preference import RiskPreferenceResult, get_risk_level
        model = RiskPreferenceResult(risk_tolerance=4.2, risk_avoidance=3.8)
        model.calculate()
        assert "进取型" in model.level

    def test_family_strength_result(self):
        from src.models.family_strength import FamilyStrengthResult
        model = FamilyStrengthResult(
            monthly_income=20000, total_assets=100,
            total_debt=20, monthly_expense=8000
        )
        assert model.net_assets == 80
        assert model.debt_to_income_ratio == 40.0

    def test_investment_exp_result(self):
        from src.models.investment_exp import InvestmentExpResult
        model = InvestmentExpResult(stock_exp=3, fund_exp=4, total_years=5)
        assert model.can_buy_stock is True
        assert model.experience_score > 0

    def test_asset_allocation_result(self):
        from src.models.asset_allocation import AssetAllocation
        alloc = AssetAllocation(
            savings_ratio=0.4, debt_ratio=0.1,
            investment_ratio=0.5, stock_ratio=0.2,
            fund_ratio=0.2, bond_ratio=0.1, cash_ratio=0.0
        )
        summary = alloc.to_summary()
        assert "存款" in summary
        assert "投资" in summary


class TestCalculator:
    def test_base_allocation_by_risk_level(self):
        from src.tools.calculator import calculate_asset_allocation
        from src.models.family_strength import FamilyStrengthResult
        from src.models.investment_exp import InvestmentExpResult
        from src.models.personality import PersonalityResult

        family = FamilyStrengthResult(monthly_income=20000, annual_income=240000, total_assets=100, liquid_assets=30, property_status=2, total_debt=20, monthly_expense=8000, debt_ratio=3, family_size=3, dependents=1, age_stage=3)
        investment = InvestmentExpResult(stock_exp=3, fund_exp=4, bond_exp=2, total_years=5, operation_freq=2)
        personality = PersonalityResult(openness=4.0, conscientiousness=3.5, extraversion=3.0, agreeableness=4.0, neuroticism=2.5)

        result = calculate_asset_allocation("进取型", family, investment, personality)
        assert result.investment_ratio == 0.70
        assert result.stock_ratio > 0
        assert result.recommendation != ""

    def test_allocation_with_low_experience(self):
        from src.tools.calculator import calculate_asset_allocation
        from src.models.family_strength import FamilyStrengthResult
        from src.models.investment_exp import InvestmentExpResult
        from src.models.personality import PersonalityResult

        family = FamilyStrengthResult(monthly_income=10000, annual_income=120000, total_assets=30, liquid_assets=10, property_status=0, total_debt=10, monthly_expense=5000, debt_ratio=3, family_size=2, dependents=0, age_stage=2)
        investment = InvestmentExpResult(stock_exp=0, fund_exp=0, total_years=0, operation_freq=1)
        personality = PersonalityResult(openness=3.0, conscientiousness=3.0, extraversion=3.0, agreeableness=3.0, neuroticism=3.0)

        result = calculate_asset_allocation("保守型", family, investment, personality)
        assert result.stock_ratio == 0
        assert result.fund_ratio > 0


class TestStorage:
    def test_save_and_load_profile(self):
        from src.tools.storage import ProfileStorage

        storage = ProfileStorage()
        profile = UserProfile(name="Test User")

        personality = {"id": "p1", "openness": 3.0, "conscientiousness": 3.0, "extraversion": 3.0, "agreeableness": 3.0, "neuroticism": 3.0, "openness_desc": "中等", "conscientiousness_desc": "中等", "extraversion_desc": "中等", "agreeableness_desc": "中等", "neuroticism_desc": "中等"}
        risk = {"id": "r1", "risk_tolerance": 3.0, "risk_avoidance": 3.0, "total_score": 3.0, "level": "平衡型", "description": "test"}
        family = {"id": "f1", "monthly_income": 20000, "annual_income": 240000, "total_assets": 100, "liquid_assets": 30, "property_status": 2, "total_debt": 20, "monthly_expense": 8000, "debt_ratio": 3, "family_size": 3, "dependents": 1, "age_stage": 3}
        investment = {"id": "i1", "stock_exp": 3, "fund_exp": 4, "bond_exp": 2, "bank_product_exp": 0, "commodity_exp": 0, "insurance_exp": 0, "etf_exp": 0, "total_years": 5, "operation_freq": 2, "current_products": "", "knowledge_level": 3}
        allocation = {"id": "a1", "savings_ratio": 0.3, "debt_ratio": 0.1, "investment_ratio": 0.6, "stock_ratio": 0.2, "fund_ratio": 0.2, "bond_ratio": 0.15, "cash_ratio": 0.05, "recommendation": "test", "created_at": "2024-01-01"}

        storage.save(profile, personality, risk, family, investment, allocation)

        profiles = storage.list_profiles()
        assert len(profiles) >= 1

        loaded = storage.load(profile.id)
        assert loaded is not None
        assert loaded["profile"]["id"] == profile.id

        md_path = storage.save_markdown(profile, personality, risk, family, investment, allocation)
        assert md_path.exists()


class TestProfileService:
    def test_calculate_scores(self):
        service = ProfileService()

        all_answers = {}
        for q_name in get_questionnaire_names():
            answers = _mock_answers(q_name)
            all_answers.update(answers)

        personality, risk, family, investment = service.calculate_scores(all_answers)

        assert 1 <= personality["openness"] <= 5
        assert 1 <= risk["total_score"] <= 5
        assert risk["level"] in ["保守型", "稳健型", "平衡型", "进取型", "激进型"]
        assert family["monthly_income"] > 0
        assert investment["total_years"] >= 0


class TestPhase1EndToEnd:
    def test_full_pipeline(self):
        service = ProfileService()
        profile = UserProfile(name="E2E Test User")

        all_answers = {}
        for q_name in get_questionnaire_names():
            answers = _mock_answers(q_name)
            all_answers.update(answers)

        personality, risk, family, investment = service.calculate_scores(all_answers)

        family_model = {k: v for k, v in family.items() if k != "id"}
        investment_model = {k: v for k, v in investment.items() if k != "id"}
        personality_model = {k: v for k, v in personality.items() if k != "id"}

        allocation = service.calculate_allocation(
            risk["level"], family_model, investment_model, personality_model
        )

        assert allocation.savings_ratio > 0
        assert allocation.investment_ratio > 0
        assert abs(allocation.savings_ratio + allocation.debt_ratio + allocation.investment_ratio - 1.0) < 0.01

        md_path = service.save_profile(profile, personality, risk, family, investment, allocation)
        assert md_path is not None
