"""数据模型"""
from .cognitive_level import CognitiveLevelResult
from .economic_strength import EconomicStrengthResult
from .risk_tolerance import RiskToleranceResult
from .personality import PersonalityResult
from .career_characteristics import CareerCharacteristicsResult
from .life_cycle import LifeCycleResult
from .investment_profile import InvestmentProfile
from .asset_allocation import AssetAllocation
from .profile import UserProfile

__all__ = [
    "CognitiveLevelResult",
    "EconomicStrengthResult",
    "RiskToleranceResult",
    "PersonalityResult",
    "CareerCharacteristicsResult",
    "LifeCycleResult",
    "InvestmentProfile",
    "AssetAllocation",
    "UserProfile",
]
