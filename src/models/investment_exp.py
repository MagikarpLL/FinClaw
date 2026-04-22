"""理财经验结果模型"""
from pydantic import BaseModel, Field


INVESTMENT_LEVELS = {
    0: "无经验",
    1: "少量经验",
    2: "1-3年经验",
    3: "3-5年经验",
    4: "5年以上经验",
}

FREQ_LEVELS = {
    1: "几乎不操作（长期持有）",
    2: "偶尔操作（每季度1-2次）",
    3: "一般（每月1-2次）",
    4: "较频繁（每周1-2次）",
    5: "非常频繁（每周多次）",
}

KNOWLEDGE_LEVELS = {
    1: "了解年化收益率",
    2: "了解夏普比率",
    3: "了解最大回撤",
    4: "了解定投",
    5: "全面了解",
}


class InvestmentExpResult(BaseModel):
    stock_exp: int = 0
    fund_exp: int = 0
    bond_exp: int = 0
    bank_product_exp: int = 0
    commodity_exp: int = 0
    insurance_exp: int = 0
    etf_exp: int = 0
    total_years: int = 0
    operation_freq: int = 0
    current_products: str = ""
    knowledge_level: int = 0

    @property
    def experience_score(self) -> float:
        scores = [
            self.stock_exp * 1.5,
            self.fund_exp * 1.2,
            self.bond_exp * 0.8,
            self.bank_product_exp * 0.8,
            self.commodity_exp * 1.0,
            self.etf_exp * 1.2,
        ]
        return sum(scores) / len(scores)

    @property
    def can_buy_stock(self) -> bool:
        return self.stock_exp >= 2

    def to_summary(self) -> str:
        return (
            f"股票经验: {INVESTMENT_LEVELS.get(self.stock_exp, '未知')}\n"
            f"基金经验: {INVESTMENT_LEVELS.get(self.fund_exp, '未知')}\n"
            f"债券经验: {INVESTMENT_LEVELS.get(self.bond_exp, '未知')}\n"
            f"银行理财经验: {INVESTMENT_LEVELS.get(self.bank_product_exp, '未知')}\n"
            f"ETF经验: {INVESTMENT_LEVELS.get(self.etf_exp, '未知')}\n"
            f"总投资年限: {self.total_years}年\n"
            f"操作频率: {FREQ_LEVELS.get(self.operation_freq, '未知')}\n"
            f"投资知识: {KNOWLEDGE_LEVELS.get(self.knowledge_level, '未知')}\n"
            f"是否可投资股票: {'是' if self.can_buy_stock else '否（建议从基金开始）'}"
        )
