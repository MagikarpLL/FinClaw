"""画像服务 - 支持新版6维问卷"""
from uuid import uuid4
import json

from ..models.cognitive_level import CognitiveLevelResult
from ..models.economic_strength import EconomicStrengthResult
from ..models.risk_tolerance import RiskToleranceResult
from ..models.personality import PersonalityResult
from ..models.career_characteristics import CareerCharacteristicsResult
from ..models.life_cycle import LifeCycleResult
from ..models.investment_profile import InvestmentProfile
from ..services.questionnaire_loader import load_questionnaire
from ..services.report_generator import ReportGenerator
from ..tools.storage import ProfileStorage


class ProfileService:
    def __init__(self):
        self.storage = ProfileStorage()
        self.report_generator = ReportGenerator()

    def run_questionnaire(self, name: str) -> dict[str, int | float | list[int]]:
        q = load_questionnaire(name)
        answers = {}
        print(f"\n{'='*50}")
        print(f"【{q['name']}】")
        print(f"{q['description']}")
        print(f"{'='*50}\n")

        for question in q["questions"]:
            while True:
                print(f"\n{question['text']}")
                if question["type"] == "choice":
                    for opt in question["options"]:
                        print(f"  {opt['value']}. {opt['label']}")
                    try:
                        val = int(input("请选择（输入数字）: ").strip())
                        if 1 <= val <= len(question["options"]):
                            answers[question["id"]] = val
                            break
                        print("请输入有效选项数字")
                    except ValueError:
                        print("请输入有效数字")
                elif question["type"] == "number":
                    unit = question.get("unit", "")
                    try:
                        val = float(input(f"请输入数值{unit and f'（单位: {unit}）'}: ").strip())
                        answers[question["id"]] = val
                        break
                    except ValueError:
                        print("请输入有效数字")
        return answers

    def calculate_all_results(self, all_answers: dict) -> tuple:
        cognitive = self._calc_cognitive(all_answers)
        economic = self._calc_economic(all_answers)
        risk_tolerance = self._calc_risk_tolerance(all_answers)
        personality = self._calc_personality(all_answers)
        career = self._calc_career(all_answers)
        life_cycle = self._calc_life_cycle(all_answers)

        return cognitive, economic, risk_tolerance, personality, career, life_cycle

    def _calc_cognitive(self, answers: dict) -> CognitiveLevelResult:
        q = load_questionnaire("cognitive_level")
        dimensions = {d["id"]: {"total": 0.0, "weight": 0.0, "count": 0} for d in q["dimensions"]}

        for question in q["questions"]:
            dim_id = question["dimension_id"]
            if question["id"] in answers:
                val = float(answers[question["id"]])
                dimensions[dim_id]["total"] += val * question.get("weight", 1.0)
                dimensions[dim_id]["weight"] += question.get("weight", 1.0)
                dimensions[dim_id]["count"] += 1

        result = CognitiveLevelResult()
        for dim_id, data in dimensions.items():
            if data["count"] > 0:
                score = data["total"] / data["weight"]
                if dim_id == "knowledge":
                    result.knowledge_score = score
                elif dim_id == "information":
                    result.information_score = score
                elif dim_id == "understanding":
                    result.understanding_score = score

        result.overall_score = (
            result.knowledge_score * 0.4 +
            result.information_score * 0.3 +
            result.understanding_score * 0.3
        )
        result.calculate()
        return result

    def _calc_economic(self, answers: dict) -> EconomicStrengthResult:
        q = load_questionnaire("economic_strength")
        dimensions = {d["id"]: {"total": 0.0, "weight": 0.0, "count": 0} for d in q["dimensions"]}

        for question in q["questions"]:
            dim_id = question["dimension_id"]
            if question["id"] in answers:
                val = float(answers[question["id"]])
                dimensions[dim_id]["total"] += val * question.get("weight", 1.0)
                dimensions[dim_id]["weight"] += question.get("weight", 1.0)
                dimensions[dim_id]["count"] += 1

        result = EconomicStrengthResult()
        for dim_id, data in dimensions.items():
            if data["count"] > 0:
                score = data["total"] / data["weight"]
                if dim_id == "income":
                    result.income_score = score
                    result.monthly_income = answers.get("es_income_1", 0)
                elif dim_id == "assets":
                    result.assets_score = score
                    asset_map = {1: 5, 2: 30, 3: 125, 4: 350, 5: 700}
                    result.total_assets = asset_map.get(int(answers.get("es_assets_1", 2)), 50)
                elif dim_id == "debt":
                    result.debt_score = score
                    debt_map = {0: 0, 1: 10, 2: 60, 3: 200, 4: 400}
                    result.total_debt = debt_map.get(int(answers.get("es_debt_1", 0)), 0)

        result.overall_score = (
            result.income_score * 0.35 +
            result.assets_score * 0.35 +
            result.debt_score * 0.30
        )
        result.calculate()
        return result

    def _calc_risk_tolerance(self, answers: dict) -> RiskToleranceResult:
        q = load_questionnaire("risk_tolerance")
        dimensions = {d["id"]: {"total": 0.0, "weight": 0.0, "count": 0} for d in q["dimensions"]}

        for question in q["questions"]:
            dim_id = question["dimension_id"]
            if question["id"] in answers:
                val = float(answers[question["id"]])
                dimensions[dim_id]["total"] += val * question.get("weight", 1.0)
                dimensions[dim_id]["weight"] += question.get("weight", 1.0)
                dimensions[dim_id]["count"] += 1

        result = RiskToleranceResult()
        for dim_id, data in dimensions.items():
            if data["count"] > 0:
                score = data["total"] / data["weight"]
                if dim_id == "financial_elasticity":
                    result.financial_elasticity = score
                elif dim_id == "psychological_stress":
                    result.psychological_stress = score
                elif dim_id == "drawdown_tolerance":
                    result.drawdown_tolerance = score

        result.overall_score = (
            result.financial_elasticity * 0.35 +
            result.psychological_stress * 0.35 +
            result.drawdown_tolerance * 0.30
        )
        result.calculate()
        return result

    def _calc_personality(self, answers: dict) -> PersonalityResult:
        q = load_questionnaire("personality")
        dimensions = {d["id"]: {"total": 0.0, "weight": 0.0, "count": 0} for d in q["dimensions"]}

        for question in q["questions"]:
            dim_id = question["dimension_id"]
            if question["id"] in answers:
                val = float(answers[question["id"]])
                dimensions[dim_id]["total"] += val * question.get("weight", 1.0)
                dimensions[dim_id]["weight"] += question.get("weight", 1.0)
                dimensions[dim_id]["count"] += 1

        result = PersonalityResult()
        for dim_id, data in dimensions.items():
            if data["count"] > 0:
                score = data["total"] / data["weight"]
                if dim_id == "openness":
                    result.openness = score
                elif dim_id == "conscientiousness":
                    result.conscientiousness = score
                elif dim_id == "extraversion":
                    result.extraversion = score
                elif dim_id == "agreeableness":
                    result.agreeableness = score
                elif dim_id == "neuroticism":
                    result.neuroticism = score
                elif dim_id == "loss_aversion":
                    result.loss_aversion = score
                elif dim_id == "time_preference":
                    result.time_preference = score
                elif dim_id == "overconfidence":
                    result.overconfidence = score
                elif dim_id == "herding":
                    result.herding = score
                elif dim_id == "anchoring":
                    result.anchoring = score
                elif dim_id == "disposition":
                    result.disposition = score

        result.calculate()
        return result

    def _calc_career(self, answers: dict) -> CareerCharacteristicsResult:
        q = load_questionnaire("career_characteristics")
        dimensions = {d["id"]: {"total": 0.0, "weight": 0.0, "count": 0} for d in q["dimensions"]}

        for question in q["questions"]:
            dim_id = question["dimension_id"]
            if question["id"] in answers:
                val = float(answers[question["id"]])
                dimensions[dim_id]["total"] += val * question.get("weight", 1.0)
                dimensions[dim_id]["weight"] += question.get("weight", 1.0)
                dimensions[dim_id]["count"] += 1

        result = CareerCharacteristicsResult()
        for dim_id, data in dimensions.items():
            if data["count"] > 0:
                score = data["total"] / data["weight"]
                if dim_id == "industry_beta":
                    result.industry_beta_score = score
                elif dim_id == "income_stability":
                    result.income_stability_score = score
                elif dim_id == "career_stage":
                    result.career_stage_score = score

        result.overall_score = (
            result.industry_beta_score * 0.40 +
            result.income_stability_score * 0.30 +
            result.career_stage_score * 0.30
        )
        result.calculate()
        return result

    def _calc_life_cycle(self, answers: dict) -> LifeCycleResult:
        q = load_questionnaire("life_cycle")
        dimensions = {d["id"]: {"total": 0.0, "weight": 0.0, "count": 0} for d in q["dimensions"]}

        for question in q["questions"]:
            dim_id = question["dimension_id"]
            if question["id"] in answers:
                val = float(answers[question["id"]])
                dimensions[dim_id]["total"] += val * question.get("weight", 1.0)
                dimensions[dim_id]["weight"] += question.get("weight", 1.0)
                dimensions[dim_id]["count"] += 1

        result = LifeCycleResult()
        for dim_id, data in dimensions.items():
            if data["count"] > 0:
                score = data["total"] / data["weight"]
                if dim_id == "age":
                    result.age_score = score
                elif dim_id == "goal_timeline":
                    result.goal_timeline_score = score
                elif dim_id == "liquidity_need":
                    result.liquidity_need_score = score

        result.overall_score = (
            result.age_score * 0.30 +
            result.goal_timeline_score * 0.35 +
            result.liquidity_need_score * 0.35
        )
        result.calculate()
        return result

    def generate_profile(
        self,
        cognitive: CognitiveLevelResult,
        economic: EconomicStrengthResult,
        risk_tolerance: RiskToleranceResult,
        personality: PersonalityResult,
        career: CareerCharacteristicsResult,
        life_cycle: LifeCycleResult,
        name: str = "",
    ) -> InvestmentProfile:
        profile = self.report_generator.generate(
            cognitive=cognitive,
            economic=economic,
            risk_tolerance=risk_tolerance,
            personality=personality,
            career=career,
            life_cycle=life_cycle,
            name=name,
        )
        self.storage.save_investment_profile(profile)
        return profile

    def save_profile_markdown(self, profile: InvestmentProfile) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        PROFILE_DIR = self.storage.PROFILE_DIR
        PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        md_path = PROFILE_DIR / f"{timestamp}_{profile.id}.md"

        content = self._generate_markdown(profile)
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(content)
        return str(md_path)

    def _generate_markdown(self, profile: InvestmentProfile) -> str:
        from datetime import datetime

        cognitive = profile.cognitive
        economic = profile.economic
        risk_tolerance = profile.risk_tolerance
        personality = profile.personality
        career = profile.career
        life_cycle = profile.life_cycle

        content = f"""# FinClaw 投资规划报告

## 基本信息
- ID: {profile.id}
- 姓名: {profile.name or '未提供'}
- 生成时间: {profile.created_at.strftime('%Y-%m-%d %H:%M:%S')}
- 有效期至: {profile.valid_until.strftime('%Y-%m-%d') if profile.valid_until else '无'}
- 置信度: {profile.confidence_score:.0%}

## 投资者画像
- 策略类型: {profile.strategy_type}
- 决策风格: {profile.decision_style}
- 持有周期: {profile.holding_period}

## 一、认知水平评估
| 维度 | 分数 | 等级 |
|------|------|------|
| 投资知识 | {cognitive.knowledge_score:.1f} | {cognitive.knowledge_level} |
| 信息获取 | {cognitive.information_score:.1f} | {cognitive.information_level} |
| 理解能力 | {cognitive.understanding_score:.1f} | {cognitive.understanding_level} |
| **综合认知** | **{cognitive.overall_score:.1f}** | **{cognitive.overall_level}** |

## 二、经济实力评估
| 维度 | 分数 | 等级 |
|------|------|------|
| 收入状况 | {economic.income_score:.1f} | {economic.income_level} |
| 资产状况 | {economic.assets_score:.1f} | {economic.assets_level} |
| 负债状况 | {economic.debt_score:.1f} | {economic.debt_level} |
| **综合实力** | **{economic.overall_score:.1f}** | **{economic.overall_level}** |
| 净资产 | {economic.net_assets:.1f}万元 | - |

## 三、风险承受力评估
| 维度 | 分数 | 等级 |
|------|------|------|
| 财务弹性 | {risk_tolerance.financial_elasticity:.1f} | {risk_tolerance.financial_elasticity_level} |
| 心理应激 | {risk_tolerance.psychological_stress:.1f} | {risk_tolerance.psychological_stress_level} |
| 回撤容忍 | {risk_tolerance.drawdown_tolerance:.1f} | {risk_tolerance.drawdown_tolerance_level} |
| **综合承受力** | **{risk_tolerance.overall_score:.1f}** | **{risk_tolerance.overall_level}** |
| 最大可接受回撤 | {risk_tolerance.max_acceptable_drawdown:.0%} | - |

## 四、性格特质评估
### 大五人格
| 维度 | 分数 | 等级 |
|------|------|------|
| 开放性 | {personality.openness:.1f} | {personality.openness_desc} |
| 责任心 | {personality.conscientiousness:.1f} | {personality.conscientiousness_desc} |
| 外向性 | {personality.extraversion:.1f} | {personality.extraversion_desc} |
| 宜人性 | {personality.agreeableness:.1f} | {personality.agreeableness_desc} |
| 情绪稳定性 | {personality.neuroticism:.1f} | {personality.neuroticism_desc} |

### 行为偏差
| 偏差类型 | 程度 | 说明 |
|----------|------|------|
| 损失厌恶 | {personality.loss_aversion:.1f} | {personality.loss_aversion_desc} |
| 时间偏好 | {personality.time_preference:.1f} | {personality.time_preference_desc} |
| 过度自信 | {personality.overconfidence:.1f} | {personality.overconfidence_desc} |
| 从众心理 | {personality.herding:.1f} | {personality.herding_desc} |
| 锚定效应 | {personality.anchoring:.1f} | {personality.anchoring_desc} |
| 处置效应 | {personality.disposition:.1f} | {personality.disposition_desc} |

## 五、职业特征评估
| 维度 | 分数 | 等级 |
|------|------|------|
| 行业贝塔 | {career.industry_beta_score:.1f} | {career.industry_beta_level} |
| 收入稳定性 | {career.income_stability_score:.1f} | {career.income_stability_level} |
| 职业阶段 | {career.career_stage_score:.1f} | {career.career_stage_level} |
| 人力资本风险 | - | {career.human_capital_risk} |

## 六、生命周期评估
| 维度 | 分数 | 等级 |
|------|------|------|
| 年龄阶段 | {life_cycle.age_score:.1f} | {life_cycle.age_level} |
| 目标期限 | {life_cycle.goal_timeline_score:.1f} | {life_cycle.goal_timeline_level} |
| 流动性需求 | {life_cycle.liquidity_need_score:.1f} | {life_cycle.liquidity_need_level} |
| 建议投资期限 | {life_cycle.investment_horizon_years}年 | - |

## 七、大类资产配置建议
| 类别 | 比例 |
|------|------|
| 股票 | {profile.asset_allocation.get('stock_ratio', 0):.0%} |
| 债券 | {profile.asset_allocation.get('bond_ratio', 0):.0%} |
| 现金 | {profile.asset_allocation.get('cash_ratio', 0):.0%} |
| 其他 | {profile.asset_allocation.get('other_ratio', 0):.0%} |

## 八、股票细分配置
| 类型 | 比例 |
|------|------|
| 价值股 | {profile.stock_allocation.get('value_ratio', 0):.0%} |
| 成长股 | {profile.stock_allocation.get('growth_ratio', 0):.0%} |
| 周期股 | {profile.stock_allocation.get('cycle_ratio', 0):.0%} |
| 其他 | {profile.stock_allocation.get('other_ratio', 0):.0%} |

## 九、基金细分配置
| 类型 | 比例 |
|------|------|
| 指数基金 | {profile.fund_allocation.get('index_ratio', 0):.0%} |
| 主动基金 | {profile.fund_allocation.get('active_ratio', 0):.0%} |
| 债券基金 | {profile.fund_allocation.get('bond_fund_ratio', 0):.0%} |
| 其他 | {profile.fund_allocation.get('other_ratio', 0):.0%} |

## 十、执行保障机制
- **入场策略**: {profile.execution_plan.get('entry_strategy', 'N/A')}
- **出场策略**: {profile.execution_plan.get('exit_strategy', 'N/A')}
- **仓位管理**: {profile.execution_plan.get('position_management', 'N/A')}

## 十一、行为偏差预警
"""
        for warning in profile.bias_warnings:
            content += f"- {warning}\n"

        content += "\n## 十二、冲突说明\n"
        if profile.conflict_notes:
            for note in profile.conflict_notes:
                content += f"- {note}\n"
        else:
            content += "无明显冲突\n"

        content += f"""
---
*本报告由 FinClaw 财富助手生成*
*评估日期: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        return content

    def display_results(self, profile: InvestmentProfile):
        print(profile.to_summary())

    def list_profiles(self) -> list[dict]:
        return self.storage.list_investment_profiles()

    def load_profile(self, profile_id: str):
        return self.storage.load_investment_profile(profile_id)

    def get_valid_profile(self):
        return self.storage.get_valid_profile()