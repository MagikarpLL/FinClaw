"""CLI 入口"""
import click

from ..services.profile_service import ProfileService
from ..services.questionnaire_loader import get_questionnaire_names
from ..tools.push import PushService, FilePusher
from ..quantitative.engine import get_engine


QUESTIONNAIRE_ORDER = [
    "cognitive_level",
    "economic_strength",
    "risk_tolerance",
    "personality",
    "career_characteristics",
    "life_cycle",
]


@click.group()
def cli():
    """FinClaw 财富助手 - 个人财富规划工具"""
    pass


@cli.command()
def start():
    """开始投资规划流程（6维度问卷评估）"""
    click.echo("\n" + "=" * 60)
    click.echo("欢迎使用 FinClaw 财富助手")
    click.echo("=" * 60)

    service = ProfileService()

    # 检查有效期内画像
    valid_profile = service.get_valid_profile()
    if valid_profile:
        click.echo("\n发现您有效期内（180天）的投资画像：")
        click.echo(f"  画像ID: {valid_profile.id}")
        click.echo(f"  策略类型: {valid_profile.strategy_type}")
        click.echo(f"  生成时间: {valid_profile.created_at.strftime('%Y-%m-%d %H:%M')}")
        click.echo(f"  有效期至: {valid_profile.valid_until.strftime('%Y-%m-%d')}")
        click.echo("")
        reuse = click.confirm("是否直接使用已有画像查看报告？", default=True)

        if reuse:
            _display_investment_profile(valid_profile)
            click.echo("\n感谢使用 FinClaw 财富助手！祝您理财顺利！\n")
            return

        click.echo("\n您选择了重新测评，开始新的评估...\n")
    else:
        # 检查旧版画像
        old_profiles = service.storage.list_profiles()
        if old_profiles:
            click.echo("\n发现旧版画像，可选择备份后重新评估。")
            backup = click.confirm("是否保留旧版画像作为备份？", default=True)
            if backup:
                service.storage.backup_profile(old_profiles[0]["id"])
                click.echo("已备份旧版画像")

    click.echo("我将帮助您完成6个维度的投资画像评估。")
    click.echo("请按提示回答以下问题...\n")

    name = click.prompt("请输入您的姓名（可选）", default="用户")

    # 收集所有问卷答案
    all_answers = {}
    for q_name in QUESTIONNAIRE_ORDER:
        answers = service.run_questionnaire(q_name)
        all_answers.update(answers)

    # 计算各维度结果
    cognitive, economic, risk_tolerance, personality, career, life_cycle = \
        service.calculate_all_results(all_answers)

    # 生成投资画像
    profile = service.generate_profile(
        cognitive=cognitive,
        economic=economic,
        risk_tolerance=risk_tolerance,
        personality=personality,
        career=career,
        life_cycle=life_cycle,
        name=name,
    )

    # 显示结果
    _display_investment_profile(profile)

    # 保存Markdown报告
    click.echo("\n" + "=" * 50)
    save = click.confirm("是否保存本次评估报告？", default=True)
    if save:
        md_path = service.save_profile_markdown(profile)
        click.echo(f"\n报告已保存至: {md_path}")

    click.echo("\n感谢使用 FinClaw 财富助手！祝您理财顺利！\n")


@cli.command()
def list_profiles():
    """查看已保存的投资画像列表"""
    service = ProfileService()
    profiles = service.list_profiles()
    if not profiles:
        click.echo("暂无保存的投资画像。")
        return

    click.echo(f"\n已保存的投资画像列表（共 {len(profiles)} 个）：")
    click.echo("")
    for i, p in enumerate(profiles, 1):
        status = "有效" if p.get("valid_until") and _is_valid(p["valid_until"]) else "已过期"
        click.echo(f"  【{i}】ID: {p['id']}")
        click.echo(f"      姓名: {p.get('name', '未提供')}")
        click.echo(f"      策略类型: {p.get('strategy_type', 'N/A')}")
        click.echo(f"      置信度: {p.get('confidence_score', 0):.0%}")
        click.echo(f"      状态: {status}")
        click.echo(f"      创建时间: {p.get('created_at', 'N/A')}")
        click.echo("")


def _is_valid(valid_until: str) -> bool:
    from datetime import datetime
    if not valid_until:
        return False
    return datetime.now() < datetime.fromisoformat(valid_until)


def _display_investment_profile(profile):
    """展示投资画像"""
    click.echo("\n" + "=" * 60)
    click.echo("【FinClaw 投资规划报告】")
    click.echo("=" * 60)

    click.echo(f"\n--- 基本信息 ---")
    click.echo(f"ID: {profile.id}")
    click.echo(f"姓名: {profile.name or '未提供'}")
    click.echo(f"置信度: {profile.confidence_score:.0%}")

    click.echo(f"\n--- 投资者画像 ---")
    click.echo(f"策略类型: {profile.strategy_type}")
    click.echo(f"决策风格: {profile.decision_style}")
    click.echo(f"持有周期: {profile.holding_period}")

    if profile.cognitive:
        click.echo(f"\n--- 认知水平 ---")
        click.echo(f"  投资知识: {profile.cognitive.knowledge_score:.1f}（{profile.cognitive.knowledge_level}）")
        click.echo(f"  信息获取: {profile.cognitive.information_score:.1f}（{profile.cognitive.information_level}）")
        click.echo(f"  理解能力: {profile.cognitive.understanding_score:.1f}（{profile.cognitive.understanding_level}）")
        click.echo(f"  综合认知: {profile.cognitive.overall_score:.1f}（{profile.cognitive.overall_level}）")

    if profile.economic:
        click.echo(f"\n--- 经济实力 ---")
        click.echo(f"  收入状况: {profile.economic.income_score:.1f}（{profile.economic.income_level}）")
        click.echo(f"  资产状况: {profile.economic.assets_score:.1f}（{profile.economic.assets_level}）")
        click.echo(f"  负债状况: {profile.economic.debt_score:.1f}（{profile.economic.debt_level}）")
        click.echo(f"  净资产: {profile.economic.net_assets:.1f}万元")

    if profile.risk_tolerance:
        click.echo(f"\n--- 风险承受力 ---")
        click.echo(f"  财务弹性: {profile.risk_tolerance.financial_elasticity:.1f}（{profile.risk_tolerance.financial_elasticity_level}）")
        click.echo(f"  心理应激: {profile.risk_tolerance.psychological_stress:.1f}（{profile.risk_tolerance.psychological_stress_level}）")
        click.echo(f"  回撤容忍: {profile.risk_tolerance.drawdown_tolerance:.1f}（{profile.risk_tolerance.drawdown_tolerance_level}）")
        click.echo(f"  最大可接受回撤: {profile.risk_tolerance.max_acceptable_drawdown:.0%}")

    if profile.personality:
        click.echo(f"\n--- 性格特质 ---")
        click.echo(f"  开放性: {profile.personality.openness:.1f}（{profile.personality.openness_desc}）")
        click.echo(f"  责任心: {profile.personality.conscientiousness:.1f}（{profile.personality.conscientiousness_desc}）")
        click.echo(f"  外向性: {profile.personality.extraversion:.1f}（{profile.personality.extraversion_desc}）")
        click.echo(f"  宜人性: {profile.personality.agreeableness:.1f}（{profile.personality.agreeableness_desc}）")
        click.echo(f"  情绪稳定性: {profile.personality.neuroticism:.1f}（{profile.personality.neuroticism_desc}）")

    click.echo(f"\n--- 大类资产配置建议 ---")
    click.echo(f"  股票: {profile.asset_allocation.get('stock_ratio', 0):.0%}")
    click.echo(f"  债券: {profile.asset_allocation.get('bond_ratio', 0):.0%}")
    click.echo(f"  现金: {profile.asset_allocation.get('cash_ratio', 0):.0%}")
    click.echo(f"  其他: {profile.asset_allocation.get('other_ratio', 0):.0%}")

    click.echo(f"\n--- 股票细分配置 ---")
    click.echo(f"  价值股: {profile.stock_allocation.get('value_ratio', 0):.0%}")
    click.echo(f"  成长股: {profile.stock_allocation.get('growth_ratio', 0):.0%}")
    click.echo(f"  周期股: {profile.stock_allocation.get('cycle_ratio', 0):.0%}")

    if profile.bias_warnings:
        click.echo(f"\n--- 行为偏差预警 ---")
        for warning in profile.bias_warnings:
            click.echo(f"  ⚠️ {warning}")

    if profile.conflict_notes:
        click.echo(f"\n--- 冲突说明 ---")
        for note in profile.conflict_notes:
            click.echo(f"  • {note}")

    click.echo("\n" + "=" * 60)


# ===== 以下是原有命令（保留兼容） =====

@cli.command()
def plan():
    """使用多Agent系统进行深度财富规划"""
    from ..agents.orchestrator import OrchestratorAgent

    click.echo("\n" + "=" * 50)
    click.echo("FinClaw 多Agent财富规划系统")
    click.echo("=" * 50)

    service = ProfileService()
    profiles = service.list_profiles()
    if not profiles:
        click.echo("\n未找到已保存的画像，请先运行 'start' 完成画像测评。")
        return

    profile_data = profiles[0]
    click.echo(f"\n加载画像: {profile_data['id']}")

    click.echo("\n正在调用多Agent系统进行分析...")
    click.echo("（这可能需要几秒钟）\n")

    orchestrator = OrchestratorAgent()
    result = orchestrator.run({
        "profile_id": profile_data["id"],
        "personality": _map_personality_from_new(profile_data),
        "risk_level": profile_data.get("strategy_type", "平衡型"),
        "family_strength": {},
        "investment_exp": {},
        "investment_ratio": 0.5,
        "can_buy_stock": True,
    })

    _display_agent_results(result, profile_data)

    from ..tools.storage import ProfileStorage
    storage = ProfileStorage()
    plan_path = storage.save_plan_result(profile_data["id"], result)
    click.echo(f"\n规划报告已保存至: {plan_path}")


def _map_personality_from_new(data: dict) -> dict:
    personality = data.get("personality_data", {})
    if isinstance(personality, str):
        import json
        personality = json.loads(personality)
    return {
        "openness": personality.get("openness", 3.0),
        "conscientiousness": personality.get("conscientiousness", 3.0),
        "extraversion": personality.get("extraversion", 3.0),
        "agreeableness": personality.get("agreeableness", 3.0),
        "neuroticism": personality.get("neuroticism", 3.0),
    }


@cli.command()
def push():
    """推送每日资讯报告"""
    click.echo("\n" + "=" * 50)
    click.echo("FinClaw 每日资讯推送")
    click.echo("=" * 50)

    service = ProfileService()
    profile = service.get_valid_profile()
    user_data = None

    if profile:
        click.echo(f"\n加载画像: {profile.id}")
        user_data = {
            "investment_ratio": profile.asset_allocation.get("stock_ratio", 0.5),
            "savings_ratio": profile.asset_allocation.get("cash_ratio", 0.3),
        }
    else:
        click.echo("\n未找到有效画像，将生成通用资讯报告。")

    click.echo("\n正在生成资讯报告...\n")

    push_service = PushService()
    push_service.add_pusher(FilePusher())

    report = push_service.generate_daily_report(user_data)

    click.echo(report)

    push_service.push(report, "每日资讯报告")

    click.echo("\n推送完成！")


@cli.command()
@click.argument("code")
@click.argument("name")
@click.option("--exchange", default="SH", help="交易所: SH/SZ")
@click.option("--industry", default="", help="所属行业")
def add_stock(code: str, name: str, exchange: str, industry: str):
    """添加股票到股票池"""
    engine = get_engine()
    success = engine.add_to_pool(code, name, exchange, industry, source="manual")
    if success:
        click.echo(f"添加成功: {code} {name}")
    else:
        click.echo(f"添加失败: {code} {name}")


@cli.command()
def list_stocks():
    """查看股票池列表"""
    engine = get_engine()
    stocks = engine.get_pool_stocks()
    if not stocks:
        click.echo("股票池为空")
        return
    click.echo(f"\n股票池 (共 {len(stocks)} 只):")
    for s in stocks:
        click.echo(f"  {s['code']} {s['name']} [{s['exchange']}] {s['industry']}")


@cli.command()
@click.argument("code")
def remove_stock(code: str):
    """从股票池移除股票"""
    engine = get_engine()
    success = engine.remove_from_pool(code)
    if success:
        click.echo(f"已移除: {code}")
    else:
        click.echo(f"移除失败: {code}")


@cli.command()
def quant():
    """运行量化选股分析"""
    click.echo("\n" + "=" * 50)
    click.echo("FinClaw 量化选股系统")
    click.echo("=" * 50)

    engine = get_engine()
    stocks = engine.get_pool_stocks()
    if not stocks:
        click.echo("\n股票池为空，请先添加股票：")
        click.echo("  python -m src.cli.main add-stock <代码> <名称>")
        click.echo("  例如: python -m src.cli.main add-stock 000001 平安银行")
        return

    click.echo(f"\n股票池共有 {len(stocks)} 只股票")
    click.echo("\n开始量化分析...\n")

    result = engine.run_batch()

    if "error" in result:
        click.echo(f"错误: {result['error']}")
        return

    stats = result["stats"]
    click.echo(f"分析完成！耗时 {stats['elapsed_seconds']:.1f} 秒")
    click.echo(f"有效股票: {stats['valid_stocks']}/{stats['total_stocks']}")
    click.echo(f"生成信号: {stats['signal_count']} 个")

    positions = result.get("positions", [])
    if positions:
        click.echo("\n" + "=" * 50)
        click.echo("【仓位建议】")
        click.echo("=" * 50)
        for i, pos in enumerate(positions[:10], 1):
            click.echo(f"\n{i}. {pos['code']} {pos.get('name', '')}")
            click.echo(f"   信号: {pos['signal_type']} | 强度: {pos['signal_strength']:.0%}")
            click.echo(f"   建议仓位: {pos['position_ratio']:.1f}% | 综合评分: {pos['final_score']:.2f}")
            click.echo(f"   原因: {pos['reason']}")
            engine.save_position(pos)
        if len(positions) > 10:
            click.echo(f"\n... 还有 {len(positions) - 10} 只股票建议")
    else:
        click.echo("\n没有符合条件的买入信号")

    click.echo("\n" + "=" * 50)


def _display_agent_results(result: dict, profile_data: dict):
    click.echo("\n" + "=" * 60)
    click.echo("【投研团队多维度分析报告】")
    click.echo("=" * 60)

    analyst_summary = result.get("analyst_summary", {})
    if analyst_summary:
        click.echo("\n--- 分析师团队观点 ---")
        for role, summary in analyst_summary.items():
            if summary:
                click.echo(f"  • {summary}")

    overall = result.get("overall_plan", {})
    click.echo("\n" + "-" * 60)
    click.echo("【首席分析师总结】")
    click.echo("-" * 60)
    click.echo(overall.get("summary", ""))

    confidence = overall.get("confidence", {})
    if confidence:
        click.echo(f"\n  [规划置信度: {confidence.get('overall', 0):.0%}]")
        click.echo(f"    数据覆盖: {', '.join(confidence.get('data_coverage', []))}")

    alloc = overall.get("asset_allocation", {})
    click.echo("\n" + "-" * 60)
    click.echo("【资产配置方案】")
    click.echo("-" * 60)
    click.echo(f"  存款建议: {alloc.get('savings', 'N/A')}")
    click.echo(f"  投资建议: {alloc.get('investment', 'N/A')}")
    click.echo(f"  负债状况: {alloc.get('debt', 'N/A')}（{alloc.get('debt_status', '')}）")

    deposit = result.get("deposit_plan", {})
    if deposit.get("deposit_types"):
        click.echo("\n  存款类型细分:")
        for dt in deposit.get("deposit_types", [])[:4]:
            ratio = dt.get("ratio", 0)
            if ratio > 0.05:
                click.echo(f"    {dt.get('type', '')}: {ratio*100:.0f}%（{dt.get('purpose', '')}）")

    debt = result.get("debt_plan", {})
    debt_info = debt.get("current_debt", {})
    click.echo("\n" + "-" * 60)
    click.echo("【负债分析】")
    click.echo("-" * 60)
    click.echo(f"  当前负债: {debt_info.get('total_debt', 0):.1f}万元")
    click.echo(f"  负债收入比: {debt_info.get('debt_to_income_ratio', 0):.1f}%")
    click.echo(f"  风险等级: {debt_info.get('risk', 'N/A')}")
    strategies = debt.get("repayment_strategy", {}).get("strategy", [])
    if strategies:
        click.echo("  还款策略:")
        for s in strategies[:3]:
            click.echo(f"    - {s}")

    invest = result.get("investment_plan", {})
    invest_advice = invest.get("investment_advice", {})
    click.echo("\n" + "-" * 60)
    click.echo("【投资分析】")
    click.echo("-" * 60)
    click.echo(f"  [投资总监] 综合评分: {invest_advice.get('overall_score', 0):.0%}")
    click.echo(f"  建议: {invest_advice.get('recommendation', 'N/A')}")
    click.echo(f"  建议仓位: {invest_advice.get('position_advice', {}).get('recommended_percentage', 'N/A')}")

    top_recs = invest_advice.get("top_recommendations", [])
    if top_recs:
        click.echo("\n  推荐标的:")
        for rec in top_recs[:3]:
            name = rec.get("name", "")
            rtype = rec.get("type", rec.get("fund_type", ""))
            desc = rec.get("description", "")[:30]
            click.echo(f"    {rtype} {name}: {desc}...")

    click.echo("\n" + "-" * 60)
    click.echo("【操作清单】")
    click.echo("-" * 60)
    for i, item in enumerate(overall.get("action_items", [])[:6], 1):
        click.echo(f"  {i}. {item}")

    warnings = overall.get("warnings", [])
    if warnings:
        click.echo("\n" + "-" * 60)
        click.echo("【风险提示】")
        click.echo("-" * 60)
        for warning in warnings:
            click.echo(f"  {warning}")

    click.echo("\n" + "=" * 60)
    click.echo("分析完成！感谢使用 FinClaw 投研团队服务。")
    click.echo("=" * 60 + "\n")


if __name__ == "__main__":
    cli()
