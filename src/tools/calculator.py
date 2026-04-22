"""资产配置计算器"""
from ..models.asset_allocation import AssetAllocation
from ..models.family_strength import FamilyStrengthResult
from ..models.investment_exp import InvestmentExpResult
from ..models.personality import PersonalityResult


BASE_ALLOCATION = {
    "保守型": {"savings": 0.50, "debt": 0.10, "investment": 0.40},
    "稳健型": {"savings": 0.40, "debt": 0.10, "investment": 0.50},
    "平衡型": {"savings": 0.30, "debt": 0.10, "investment": 0.60},
    "进取型": {"savings": 0.20, "debt": 0.10, "investment": 0.70},
    "激进型": {"savings": 0.10, "debt": 0.10, "investment": 0.80},
}

RISK_INVESTMENT_SPLIT = {
    "保守型": {"stock": 0.10, "fund": 0.50, "bond": 0.35, "cash": 0.05},
    "稳健型": {"stock": 0.20, "fund": 0.45, "bond": 0.30, "cash": 0.05},
    "平衡型": {"stock": 0.35, "fund": 0.35, "bond": 0.25, "cash": 0.05},
    "进取型": {"stock": 0.50, "fund": 0.30, "bond": 0.15, "cash": 0.05},
    "激进型": {"stock": 0.60, "fund": 0.25, "bond": 0.10, "cash": 0.05},
}


def calculate_asset_allocation(
    risk_level: str,
    family: FamilyStrengthResult,
    investment: InvestmentExpResult,
    personality: PersonalityResult,
) -> AssetAllocation:
    base = BASE_ALLOCATION.get(risk_level, BASE_ALLOCATION["平衡型"])
    split = RISK_INVESTMENT_SPLIT.get(risk_level, RISK_INVESTMENT_SPLIT["平衡型"])

    savings_ratio = base["savings"]
    debt_ratio = base["debt"]
    investment_ratio = base["investment"]

    if family.net_assets < 0:
        savings_ratio += 0.10
        investment_ratio -= 0.10
    elif family.debt_to_income_ratio > 50:
        savings_ratio += 0.05
        investment_ratio -= 0.05

    if family.liquid_ratio < 20:
        savings_ratio += 0.05
        investment_ratio -= 0.05

    if personality.conscientiousness < 2.5:
        split = {
            "stock": split["stock"] * 0.8,
            "fund": split["fund"] * 1.2,
            "bond": split["bond"] * 1.1,
            "cash": split["cash"],
        }

    if personality.neuroticism > 4.0:
        split["stock"] *= 0.7
        split["fund"] *= 1.2
        split["bond"] *= 1.1

    can_buy_stock = investment.can_buy_stock
    if not can_buy_stock:
        stock_ratio = 0.0
        fund_ratio = investment_ratio * 0.85
        bond_ratio = investment_ratio * 0.15
        cash_ratio = investment_ratio * 0.0
    else:
        stock_ratio = investment_ratio * split["stock"]
        fund_ratio = investment_ratio * split["fund"]
        bond_ratio = investment_ratio * split["bond"]
        cash_ratio = investment_ratio * split["cash"]

    recommendation = _generate_recommendation(
        risk_level, savings_ratio, debt_ratio, investment_ratio,
        stock_ratio, fund_ratio, bond_ratio, can_buy_stock,
        family, investment
    )

    return AssetAllocation(
        savings_ratio=savings_ratio,
        debt_ratio=debt_ratio,
        investment_ratio=investment_ratio,
        stock_ratio=stock_ratio,
        fund_ratio=fund_ratio,
        bond_ratio=bond_ratio,
        cash_ratio=cash_ratio,
        recommendation=recommendation,
    )


def _generate_recommendation(
    risk_level: str,
    savings_ratio: float,
    debt_ratio: float,
    investment_ratio: float,
    stock_ratio: float,
    fund_ratio: float,
    bond_ratio: float,
    can_buy_stock: bool,
    family: FamilyStrengthResult,
    investment: InvestmentExpResult,
) -> str:
    lines = [
        f"根据您的风险偏好（{risk_level}）和家庭状况，为您推荐以下资产配置方案：",
        "",
        f"1. 存款建议保持{savings_ratio:.0%}，作为家庭应急资金和生活保障。",
        "",
        f"2. 负债控制在{debt_ratio:.0%}，注意负债收入比合理范围。",
        "",
    ]

    if investment_ratio > 0:
        lines.append(f"3. 投资比例建议为{investment_ratio:.0%}，具体分配如下：")
        if can_buy_stock and stock_ratio > 0:
            lines.append(f"   - 股票投资：{stock_ratio:.0%}（建议关注基本面良好的蓝筹股）")
        lines.append(f"   - 基金投资：{fund_ratio:.0%}（推荐指数基金或优质主动管理基金）")
        if bond_ratio > 0:
            lines.append(f"   - 债券投资：{bond_ratio:.0%}（可考虑纯债基金或国债）")

    if not can_buy_stock:
        lines.append("")
        lines.append("4. 由于您的股票投资经验较少，建议先从基金定投开始，逐步积累经验。")

    if investment.total_years < 1:
        lines.append("")
        lines.append("5. 作为投资新手，建议采用定投策略，平摊成本，降低择时风险。")

    if family.liquid_ratio < 30:
        lines.append("")
        lines.append(f"6. 您当前的流动资产比例较低，建议预留至少{0.2*family.total_assets:.1f}万元作为应急资金。")

    return "\n".join(lines)
