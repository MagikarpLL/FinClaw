"""存储工具"""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from ..models.profile import UserProfile


BASE_DIR = Path(__file__).parent.parent.parent
DB_PATH = BASE_DIR / "data" / "finclaw.db"
OUTPUT_DIR = BASE_DIR / "output"
PROFILE_DIR = BASE_DIR / "data" / "profiles"


class ProfileStorage:
    def __init__(self):
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        PROFILE_DIR.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                id TEXT PRIMARY KEY,
                name TEXT,
                created_at TEXT,
                updated_at TEXT
            );

            CREATE TABLE IF NOT EXISTS personality_results (
                id TEXT PRIMARY KEY,
                profile_id TEXT,
                openness REAL, conscientiousness REAL,
                extraversion REAL, agreeableness REAL,
                neuroticism REAL,
                openness_desc TEXT, conscientiousness_desc TEXT,
                extraversion_desc TEXT, agreeableness_desc TEXT,
                neuroticism_desc TEXT,
                FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
            );

            CREATE TABLE IF NOT EXISTS risk_preference_results (
                id TEXT PRIMARY KEY,
                profile_id TEXT,
                risk_tolerance REAL, risk_avoidance REAL,
                total_score REAL, level TEXT, description TEXT,
                FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
            );

            CREATE TABLE IF NOT EXISTS family_strength_results (
                id TEXT PRIMARY KEY,
                profile_id TEXT,
                monthly_income REAL, annual_income REAL,
                total_assets REAL, liquid_assets REAL,
                property_status INTEGER, total_debt REAL,
                monthly_expense REAL, debt_ratio INTEGER,
                family_size INTEGER, dependents INTEGER,
                age_stage INTEGER,
                FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
            );

            CREATE TABLE IF NOT EXISTS investment_exp_results (
                id TEXT PRIMARY KEY,
                profile_id TEXT,
                stock_exp INTEGER, fund_exp INTEGER,
                bond_exp INTEGER, bank_product_exp INTEGER,
                commodity_exp INTEGER, insurance_exp INTEGER,
                etf_exp INTEGER, total_years INTEGER,
                operation_freq INTEGER, current_products TEXT,
                knowledge_level INTEGER,
                FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
            );

            CREATE TABLE IF NOT EXISTS asset_allocations (
                id TEXT PRIMARY KEY,
                profile_id TEXT,
                savings_ratio REAL, debt_ratio REAL,
                investment_ratio REAL,
                stock_ratio REAL, fund_ratio REAL,
                bond_ratio REAL, cash_ratio REAL,
                recommendation TEXT, created_at TEXT,
                FOREIGN KEY (profile_id) REFERENCES user_profiles(id)
            );

            CREATE TABLE IF NOT EXISTS investment_profiles (
                id TEXT PRIMARY KEY,
                name TEXT,
                created_at TEXT,
                updated_at TEXT,
                valid_until TEXT,
                strategy_type TEXT,
                decision_style TEXT,
                holding_period TEXT,
                cognitive_data TEXT,
                economic_data TEXT,
                risk_tolerance_data TEXT,
                personality_data TEXT,
                career_data TEXT,
                life_cycle_data TEXT,
                asset_allocation TEXT,
                stock_allocation TEXT,
                fund_allocation TEXT,
                execution_plan TEXT,
                bias_warnings TEXT,
                conflict_notes TEXT,
                confidence_score REAL
            );
        """)
        conn.commit()
        conn.close()

    def save(
        self,
        profile: UserProfile,
        personality: dict[str, Any],
        risk: dict[str, Any],
        family: dict[str, Any],
        investment: dict[str, Any],
        allocation: dict[str, Any],
    ):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT OR REPLACE INTO user_profiles VALUES (?, ?, ?, ?)",
            (profile.id, profile.name, profile.created_at.isoformat(), datetime.now().isoformat()),
        )

        cursor.execute(
            "INSERT OR REPLACE INTO personality_results VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                personality["id"],
                profile.id,
                personality["openness"],
                personality["conscientiousness"],
                personality["extraversion"],
                personality["agreeableness"],
                personality["neuroticism"],
                personality["openness_desc"],
                personality["conscientiousness_desc"],
                personality["extraversion_desc"],
                personality["agreeableness_desc"],
                personality["neuroticism_desc"],
            ),
        )

        cursor.execute(
            "INSERT OR REPLACE INTO risk_preference_results VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                risk["id"],
                profile.id,
                risk["risk_tolerance"],
                risk["risk_avoidance"],
                risk["total_score"],
                risk["level"],
                risk["description"],
            ),
        )

        cursor.execute(
            "INSERT OR REPLACE INTO family_strength_results VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                family["id"],
                profile.id,
                family["monthly_income"],
                family["annual_income"],
                family["total_assets"],
                family["liquid_assets"],
                family["property_status"],
                family["total_debt"],
                family["monthly_expense"],
                family["debt_ratio"],
                family["family_size"],
                family["dependents"],
                family["age_stage"],
            ),
        )

        cursor.execute(
            "INSERT OR REPLACE INTO investment_exp_results VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                investment["id"],
                profile.id,
                investment["stock_exp"],
                investment["fund_exp"],
                investment["bond_exp"],
                investment["bank_product_exp"],
                investment["commodity_exp"],
                investment["insurance_exp"],
                investment["etf_exp"],
                investment["total_years"],
                investment["operation_freq"],
                investment["current_products"],
                investment["knowledge_level"],
            ),
        )

        cursor.execute(
            "INSERT OR REPLACE INTO asset_allocations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                allocation["id"],
                profile.id,
                allocation["savings_ratio"],
                allocation["debt_ratio"],
                allocation["investment_ratio"],
                allocation["stock_ratio"],
                allocation["fund_ratio"],
                allocation["bond_ratio"],
                allocation["cash_ratio"],
                allocation["recommendation"],
                allocation["created_at"],
            ),
        )

        conn.commit()
        conn.close()

    def save_markdown(
        self,
        profile: UserProfile,
        personality: dict[str, Any],
        risk: dict[str, Any],
        family: dict[str, Any],
        investment: dict[str, Any],
        allocation: dict[str, Any],
    ):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        md_path = PROFILE_DIR / f"{timestamp}_{profile.id}.md"

        content = f"""# FinClaw 用户画像报告

## 基本信息
- ID: {profile.id}
- 创建时间: {profile.created_at.strftime('%Y-%m-%d %H:%M:%S')}
- 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 大五人格

| 维度 | 分数 | 等级 |
|------|------|------|
| 开放性 | {personality['openness']:.1f} | {personality['openness_desc']} |
| 责任心 | {personality['conscientiousness']:.1f} | {personality['conscientiousness_desc']} |
| 外向性 | {personality['extraversion']:.1f} | {personality['extraversion_desc']} |
| 宜人性 | {personality['agreeableness']:.1f} | {personality['agreeableness_desc']} |
| 情绪稳定性 | {personality['neuroticism']:.1f} | {personality['neuroticism_desc']} |

## 风险偏好
- 风险承受能力: {risk['risk_tolerance']:.1f}
- 风险回避态度: {risk['risk_avoidance']:.1f}
- 风险总分: {risk['total_score']:.1f}
- 风险等级: **{risk['level']}**
- 说明: {risk['description']}

## 家庭实力
- 月收入: {family['monthly_income']:.0f}元
- 年收入: {family['annual_income']:.0f}元
- 总资产: {family['total_assets']:.1f}万元
- 流动资产: {family['liquid_assets']:.1f}万元
- 净资产: {family['total_assets'] - family['total_debt']:.1f}万元
- 负债总额: {family['total_debt']:.1f}万元
- 月固定支出: {family['monthly_expense']:.0f}元
- 家庭人口: {family['family_size']}人
- 被抚养/赡养人数: {family['dependents']}人

## 理财经验
- 股票经验: {'有' if investment['stock_exp'] > 0 else '无'}
- 基金经验: {'有' if investment['fund_exp'] > 0 else '无'}
- 总投资年限: {investment['total_years']}年
- 操作频率: {'频繁' if investment['operation_freq'] >= 3 else '一般'}

## 资产配置建议

| 类别 | 比例 |
|------|------|
| 存款 | {allocation['savings_ratio']:.0%} |
| 负债 | {allocation['debt_ratio']:.0%} |
| 投资 | {allocation['investment_ratio']:.0%} |
|   股票 | {allocation['stock_ratio']:.0%} |
|   基金 | {allocation['fund_ratio']:.0%} |
|   债券 | {allocation['bond_ratio']:.0%} |
|   现金 | {allocation['cash_ratio']:.0%} |

### 建议说明
{allocation['recommendation']}

---
*本报告由 FinClaw 财富助手生成*
"""
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(content)

        return md_path

    def load(self, profile_id: str) -> dict[str, Any] | None:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM user_profiles WHERE id = ?", (profile_id,))
        profile_row = cursor.fetchone()
        if not profile_row:
            return None

        cursor.execute("SELECT * FROM personality_results WHERE profile_id = ?", (profile_id,))
        personality_row = cursor.fetchone()

        cursor.execute("SELECT * FROM risk_preference_results WHERE profile_id = ?", (profile_id,))
        risk_row = cursor.fetchone()

        cursor.execute("SELECT * FROM family_strength_results WHERE profile_id = ?", (profile_id,))
        family_row = cursor.fetchone()

        cursor.execute("SELECT * FROM investment_exp_results WHERE profile_id = ?", (profile_id,))
        investment_row = cursor.fetchone()

        cursor.execute("SELECT * FROM asset_allocations WHERE profile_id = ?", (profile_id,))
        allocation_row = cursor.fetchone()

        conn.close()

        return {
            "profile": dict(profile_row),
            "personality": dict(personality_row) if personality_row else None,
            "risk": dict(risk_row) if risk_row else None,
            "family": dict(family_row) if family_row else None,
            "investment": dict(investment_row) if investment_row else None,
            "allocation": dict(allocation_row) if allocation_row else None,
        }

    def list_profiles(self) -> list[dict]:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM user_profiles ORDER BY updated_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def backup_profile(self, profile_id: str) -> bool:
        """备份指定画像（通过复制MD文件实现）"""
        import shutil

        md_files = list(PROFILE_DIR.glob(f"*_{profile_id}.md"))
        if not md_files:
            return False
        backup_dir = PROFILE_DIR / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        for md_file in md_files:
            backup_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{md_file.name}"
            shutil.copy(md_file, backup_dir / backup_name)
        return True

    def save_plan_result(self, profile_id: str, plan_result: dict[str, Any]) -> str:
        """保存多Agent规划结果到文件"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        plan_dir = OUTPUT_DIR / "plans"
        plan_dir.mkdir(parents=True, exist_ok=True)
        filepath = plan_dir / f"{timestamp}_plan_{profile_id}.md"

        content = f"""# FinClaw 多Agent财富规划报告

## 基本信息
- 画像ID: {profile_id}
- 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 分析师团队观点
{self._format_dict(plan_result.get("analyst_summary", {}))}

## 首席分析师总结
{plan_result.get("overall_plan", {}).get("summary", "")}

## 资产配置方案
{self._format_dict(plan_result.get("overall_plan", {}).get("asset_allocation", {}))}

## 存款规划
{self._format_deposit(plan_result.get("deposit_plan", {}))}

## 负债分析
{self._format_debt(plan_result.get("debt_plan", {}))}

## 投资分析
{self._format_investment(plan_result.get("investment_plan", {}))}

## 操作清单
{self._format_list(plan_result.get("overall_plan", {}).get("action_items", []))}

## 风险提示
{self._format_list(plan_result.get("overall_plan", {}).get("warnings", []))}

---
*本报告由 FinClaw 财富助手自动生成*
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return str(filepath)

    def _format_dict(self, d: dict) -> str:
        if not d:
            return "N/A"
        return "\n".join(f"- {k}: {v}" for k, v in d.items() if not k.startswith("_"))

    def _format_deposit(self, deposit: dict) -> str:
        lines = [f"- 建议存款比例: {deposit.get('recommended_savings_ratio', 'N/A')}"]
        for dt in deposit.get("deposit_types", [])[:4]:
            ratio = dt.get("ratio", 0)
            if ratio > 0.05:
                lines.append(f"  - {dt.get('type', '')}: {ratio:.0%}（{dt.get('purpose', '')}）")
        return "\n".join(lines) if lines else "N/A"

    def _format_debt(self, debt: dict) -> str:
        info = debt.get("current_debt", {})
        lines = [
            f"- 当前负债: {info.get('total_debt', 0):.1f}万元",
            f"- 负债收入比: {info.get('debt_to_income_ratio', 0):.1f}%",
            f"- 风险等级: {info.get('risk', 'N/A')}",
        ]
        strategies = debt.get("repayment_strategy", {}).get("strategy", [])
        if strategies:
            lines.append("- 还款策略:")
            for s in strategies[:3]:
                lines.append(f"  - {s}")
        return "\n".join(lines)

    def _format_investment(self, invest: dict) -> str:
        advice = invest.get("investment_advice", {})
        lines = [
            f"- 综合评分: {advice.get('overall_score', 0):.0%}",
            f"- 建议: {advice.get('recommendation', 'N/A')}",
        ]
        top_recs = advice.get("top_recommendations", [])
        if top_recs:
            lines.append("- 推荐标的:")
            for rec in top_recs[:3]:
                name = rec.get("name", "")
                rtype = rec.get("type", rec.get("fund_type", ""))
                lines.append(f"  - {rtype} {name}")
        return "\n".join(lines)

    def _format_list(self, items: list) -> str:
        if not items:
            return "N/A"
        return "\n".join(f"- {item}" for item in items)

    def save_investment_profile(self, profile) -> str:
        """保存完整投资画像"""
        import json

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute(
            """INSERT OR REPLACE INTO investment_profiles VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )""",
            (
                profile.id,
                profile.name,
                profile.created_at.isoformat(),
                datetime.now().isoformat(),
                profile.valid_until.isoformat() if profile.valid_until else None,
                profile.strategy_type,
                profile.decision_style,
                profile.holding_period,
                json.dumps(profile.cognitive.model_dump() if profile.cognitive else {}, ensure_ascii=False),
                json.dumps(profile.economic.model_dump() if profile.economic else {}, ensure_ascii=False),
                json.dumps(profile.risk_tolerance.model_dump() if profile.risk_tolerance else {}, ensure_ascii=False),
                json.dumps(profile.personality.model_dump() if profile.personality else {}, ensure_ascii=False),
                json.dumps(profile.career.model_dump() if profile.career else {}, ensure_ascii=False),
                json.dumps(profile.life_cycle.model_dump() if profile.life_cycle else {}, ensure_ascii=False),
                json.dumps(profile.asset_allocation, ensure_ascii=False),
                json.dumps(profile.stock_allocation, ensure_ascii=False),
                json.dumps(profile.fund_allocation, ensure_ascii=False),
                json.dumps(profile.execution_plan, ensure_ascii=False),
                json.dumps(profile.bias_warnings, ensure_ascii=False),
                json.dumps(profile.conflict_notes, ensure_ascii=False),
                profile.confidence_score,
            ),
        )

        conn.commit()
        conn.close()

        return profile.id

    def load_investment_profile(self, profile_id: str):
        """加载投资画像"""
        import json

        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM investment_profiles WHERE id = ?", (profile_id,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        data = dict(row)

        from ..models.investment_profile import InvestmentProfile
        from ..models.cognitive_level import CognitiveLevelResult
        from ..models.economic_strength import EconomicStrengthResult
        from ..models.risk_tolerance import RiskToleranceResult
        from ..models.personality import PersonalityResult
        from ..models.career_characteristics import CareerCharacteristicsResult
        from ..models.life_cycle import LifeCycleResult

        profile = InvestmentProfile()
        profile.id = data["id"]
        profile.name = data["name"]
        profile.created_at = datetime.fromisoformat(data["created_at"])
        profile.updated_at = datetime.fromisoformat(data["updated_at"])
        profile.valid_until = datetime.fromisoformat(data["valid_until"]) if data["valid_until"] else None
        profile.strategy_type = data["strategy_type"]
        profile.decision_style = data["decision_style"]
        profile.holding_period = data["holding_period"]

        if data["cognitive_data"]:
            profile.cognitive = CognitiveLevelResult(**json.loads(data["cognitive_data"]))
        if data["economic_data"]:
            profile.economic = EconomicStrengthResult(**json.loads(data["economic_data"]))
        if data["risk_tolerance_data"]:
            profile.risk_tolerance = RiskToleranceResult(**json.loads(data["risk_tolerance_data"]))
        if data["personality_data"]:
            profile.personality = PersonalityResult(**json.loads(data["personality_data"]))
        if data["career_data"]:
            profile.career = CareerCharacteristicsResult(**json.loads(data["career_data"]))
        if data["life_cycle_data"]:
            profile.life_cycle = LifeCycleResult(**json.loads(data["life_cycle_data"]))

        profile.asset_allocation = json.loads(data["asset_allocation"]) if data["asset_allocation"] else {}
        profile.stock_allocation = json.loads(data["stock_allocation"]) if data["stock_allocation"] else {}
        profile.fund_allocation = json.loads(data["fund_allocation"]) if data["fund_allocation"] else {}
        profile.execution_plan = json.loads(data["execution_plan"]) if data["execution_plan"] else {}
        profile.bias_warnings = json.loads(data["bias_warnings"]) if data["bias_warnings"] else []
        profile.conflict_notes = json.loads(data["conflict_notes"]) if data["conflict_notes"] else []
        profile.confidence_score = data["confidence_score"]

        return profile

    def list_investment_profiles(self) -> list[dict]:
        """列出所有投资画像"""
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, created_at, updated_at, valid_until, strategy_type, confidence_score FROM investment_profiles ORDER BY updated_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_valid_profile(self):
        """获取有效期内最新的投资画像"""
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute(
            "SELECT id FROM investment_profiles WHERE valid_until > ? ORDER BY updated_at DESC LIMIT 1",
            (now,)
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return self.load_investment_profile(row["id"])
        return None

    def is_profile_valid(self, profile_id: str) -> bool:
        """检查画像是否在有效期内"""
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute(
            "SELECT id FROM investment_profiles WHERE id = ? AND valid_until > ?",
            (profile_id, now)
        )
        row = cursor.fetchone()
        conn.close()
        return row is not None
