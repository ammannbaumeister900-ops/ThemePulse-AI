from __future__ import annotations

from datetime import date

from app.schemas.mainline_decision import (
    CatalystEvidence,
    EvidenceScoreItem,
    ExpectationGapEvidence,
    HeatEvidence,
    InvalidationRuleEvidence,
    LifecycleEvidence,
    MainlineChainNode,
    MainlineDecisionCard,
    MainlineDataQualityStatus,
    MainlineDecisionDetailResponse,
    MainlineDecisionResponse,
    PricePositionEvidence,
    ScoreSection,
    StockCandidateEvidence,
    StockPurityEvidence,
    TransmissionEvidence,
)
from app.services.mainline_data_provider import MainlineDecisionSeed, load_mainline_source
from app.services.mainline_decision_rules import (
    calculate_mainline_score,
    calculate_opportunity_score,
    calculate_risk_score,
    classify_lifecycle_stage,
    classify_signal,
)


def _build_card(seed: MainlineDecisionSeed, today: date) -> MainlineDecisionCard:
    score = (
        calculate_opportunity_score(seed.metrics)
        if seed.kind == "opportunity"
        else calculate_risk_score(seed.metrics)
    )

    return MainlineDecisionCard(
        theme_id=seed.theme_id,
        name=seed.name,
        kind=seed.kind,
        chain_position=seed.chain_position,
        chain_node_ids=seed.chain_node_ids,
        lifecycle_stage=classify_lifecycle_stage(seed.metrics),
        score=score,
        mainline_score=calculate_mainline_score(seed.metrics),
        score_delta_7d=round(seed.metrics.heat_delta_7d, 1),
        score_delta_30d=round(seed.metrics.heat_delta_30d, 1),
        signal=classify_signal(seed.metrics),
        signal_label=_signal_label(classify_signal(seed.metrics), seed.metrics),
        reason=seed.reason,
        action=seed.action,
        risk_hint=seed.risk_hint,
        confidence=seed.confidence,
        evidence_count=seed.evidence_count,
        stock_role_type=seed.stock_role_type,
        updated_at=today,
        evidence_href=seed.evidence_href,
    )


def _signal_label(signal: str, metrics: MainlineRuleInput) -> str:
    if signal == "worth_tracking":
        return "值得埋伏"
    if signal == "watch":
        return "启动迹象"
    if signal == "pullback_watch":
        return "回调低吸观察"
    if signal == "reduce":
        return "基本面证伪风险" if metrics.invalidation_score >= 70 else "考虑减仓/止盈"
    if signal == "overheated":
        if metrics.leader_stalling_score >= 70:
            return "龙头滞涨"
        if metrics.crowding_score >= 80:
            return "高位拥挤"
        return "情绪过热"
    return "数据不足"


def _stock_candidates(seed: MainlineDecisionSeed) -> list[StockCandidateEvidence]:
    return [
        StockCandidateEvidence(
            code=str(item.get("code", "")),
            name=str(item.get("name", "")),
            pct_change=float(item.get("pct_change", 0) or 0),
            turnover_amount=float(item.get("turnover_amount", 0) or 0),
            purity_score=float(item.get("purity_score", 0) or 0),
            role_type=str(item.get("role_type", "待验证")),
            reason=str(item.get("reason", "真实成分股行情映射，业务纯度待公告/财报验证。")),
            risks=[str(risk) for risk in item.get("risks", [])],
        )
        for item in seed.stocks
    ]


def _detail_text(seed: MainlineDecisionSeed, key: str, fallback: str) -> str:
    return str(seed.detail.get(key) or fallback)


def get_mainline_decision_overview() -> MainlineDecisionResponse:
    today = date(2026, 6, 20)
    source = load_mainline_source()
    today = source.market.as_of
    seeds = source.records
    cards = [_build_card(seed, today) for seed in seeds]

    return MainlineDecisionResponse(
        market=source.market,
        data_quality=MainlineDataQualityStatus(
            status=source.quality.status,
            source_path=source.quality.source_path,
            warnings=source.quality.warnings,
        ),
        opportunities=[card for card in cards if card.kind == "opportunity"],
        risks=[card for card in cards if card.kind == "risk"],
        chain_map=[
            MainlineChainNode(id="compute", name="芯片/算力", heat_change="高位震荡", fund_strength="强", lifecycle_stage="主升期", status="rising", related_theme_ids=[]),
            MainlineChainNode(id="server", name="AI服务器", heat_change="高", fund_strength="强", lifecycle_stage="扩散期", status="rising", related_theme_ids=[]),
            MainlineChainNode(id="optical", name="光模块/CPO", heat_change="过热", fund_strength="拥挤", lifecycle_stage="高潮期", status="overheated", related_theme_ids=[201]),
            MainlineChainNode(id="pcb", name="PCB/CCL", heat_change="升温", fund_strength="中强", lifecycle_stage="扩散早期", status="starting", related_theme_ids=[]),
            MainlineChainNode(id="mlcc", name="被动元件/MLCC", heat_change="升温", fund_strength="中", lifecycle_stage="启动期", status="starting", related_theme_ids=[101]),
            MainlineChainNode(id="cooling", name="液冷散热", heat_change="升温", fund_strength="中强", lifecycle_stage="启动期", status="starting", related_theme_ids=[102]),
            MainlineChainNode(id="power", name="电源/连接器", heat_change="观察", fund_strength="中", lifecycle_stage="潜伏期", status="watch", related_theme_ids=[]),
            MainlineChainNode(id="materials", name="上游材料", heat_change="升温", fund_strength="中", lifecycle_stage="潜伏期", status="watch", related_theme_ids=[101, 102]),
            MainlineChainNode(id="equipment", name="设备", heat_change="观察", fund_strength="弱", lifecycle_stage="观察期", status="watch", related_theme_ids=[]),
            MainlineChainNode(id="application", name="AI应用", heat_change="分化", fund_strength="弱", lifecycle_stage="扩散后期", status="cooling", related_theme_ids=[202]),
        ],
    )


def get_mainline_decision_detail(theme_id: int) -> MainlineDecisionDetailResponse:
    today = date(2026, 6, 20)
    source = load_mainline_source()
    today = source.market.as_of
    seed = next((item for item in source.records if item.theme_id == theme_id), None)
    if seed is None:
        raise KeyError(theme_id)

    card = _build_card(seed, today)
    metrics = seed.metrics
    stocks = _stock_candidates(seed)

    response = MainlineDecisionDetailResponse(
        theme_id=card.theme_id,
        name=card.name,
        chain_position=card.chain_position,
        kind=card.kind,
        score=card.score,
        mainline_score=card.mainline_score,
        signal=card.signal,
        signal_label=card.signal_label,
        action=card.action,
        risk_hint=card.risk_hint,
        updated_at=card.updated_at,
        lifecycle=LifecycleEvidence(
            stage=card.lifecycle_stage,
            reason=seed.reason,
            recent_change="由观察样本进入规则化判断，真实阶段变化待接入历史数据后确认。",
            confidence=card.confidence,
        ),
        fundamentals=ScoreSection(
            summary="基本面样例以需求、供给、价格和订单验证为主，当前用于验证证据页结构。",
            items=[
                EvidenceScoreItem(label="需求强度", score=metrics.fundamental_score, evidence="AI服务器高端被动元件需求抬升。", source_level="B"),
                EvidenceScoreItem(label="供给约束", score=76, evidence="高端材料和粉体环节扩产周期较长。", source_level="B"),
                EvidenceScoreItem(label="价格变化", score=68, evidence="部分规格涨价预期升温，仍需公告或产业数据确认。", source_level="C"),
                EvidenceScoreItem(label="订单/客户验证", score=64, evidence="需要继续核验上市公司业务占比和客户结构。", source_level="C"),
            ],
        ),
        capital=ScoreSection(
            summary="资金侧显示从已拥挤方向向上游材料端传导，但强度仍处中等。",
            items=[
                EvidenceScoreItem(label="资金强度", score=metrics.fund_score, evidence="样例资金强度处于中等偏上。", source_level="C"),
                EvidenceScoreItem(label="龙头/中军表现", score=metrics.leader_strength_score, evidence="当前样例未给出强龙头确认，等待放量突破。", source_level="C"),
                EvidenceScoreItem(label="成交扩散", score=metrics.transmission_score, evidence="资金从MLCC本体向上游材料传导。", source_level="B"),
            ],
        ),
        heat=HeatEvidence(
            current_score=metrics.heat_score,
            delta_7d=metrics.heat_delta_7d,
            delta_30d=metrics.heat_delta_30d,
            acceleration="低位升温，未进入极端热度。",
            source_structure=[
                EvidenceScoreItem(label="产业证据", score=70, evidence="产业链需求和涨价预期贡献主要热度。", source_level="B"),
                EvidenceScoreItem(label="媒体讨论", score=42, evidence="主流财经讨论仍未过热。", source_level="C"),
                EvidenceScoreItem(label="社交热度", score=25, evidence="股吧和社群热度占比低。", source_level="D"),
            ],
        ),
        price_position=PricePositionEvidence(
            summary="价格位置尚未严重透支，适合作为观察样本而非追高样本。",
            ma20_position="略高于20日均线",
            ma60_position="接近60日趋势上沿",
            ma120_position="处于中期修复区",
            structure_flags=["未高位放量滞涨", "等待低位放量确认", "未触发趋势证伪"],
        ),
        transmission=TransmissionEvidence(
            upstream="陶瓷粉体、电极材料、设备",
            downstream_demand="AI服务器高端MLCC需求",
            adjacent_themes=["被动元件/MLCC", "AI服务器", "上游材料"],
            current_layer="MLCC上游材料",
            next_possible_layers=["陶瓷粉体", "电极材料", "材料设备"],
            probability="high",
            evidence="MLCC本体热度已扩散，上游材料端交易仍不充分。",
        ),
        expectation_gap=ExpectationGapEvidence(
            score=metrics.expectation_gap_score,
            summary="基本面较强但市场热度仍低，存在预期差。",
            drivers=["基本面强但热度低", "产业链相邻环节已走强", "未来催化剂仍待验证"],
        ),
        invalidation_rules=[
            InvalidationRuleEvidence(rule_description="高端MLCC交期缩短", current_status="not_triggered", evidence="当前样例未显示交期缩短。"),
            InvalidationRuleEvidence(rule_description="涨价无法持续", current_status="not_triggered", evidence="涨价预期仍需跟踪。"),
            InvalidationRuleEvidence(rule_description="相关公司业务占比过低", current_status="partially_triggered", evidence="业务纯度仍需逐家公司验证。"),
        ],
        catalysts=[
            CatalystEvidence(
                event_name="海外AI服务器供应链月度数据",
                event_type="行业数据",
                event_date=date(2026, 7, 5),
                importance_score=72,
                expected_impact="验证高端MLCC需求持续性。",
                is_realized=False,
                market_reaction_after_realized="未兑现",
            ),
            CatalystEvidence(
                event_name="重点公司中报预告窗口",
                event_type="业绩预告",
                event_date=date(2026, 7, 15),
                importance_score=68,
                expected_impact="验证订单和利润弹性。",
                is_realized=False,
                market_reaction_after_realized="未兑现",
            ),
        ],
        stock_purity=StockPurityEvidence(
            role_type=seed.stock_role_type,
            score=74 if seed.kind == "opportunity" else 38,
            summary="当前是方向级样例，股票纯度需要后续接入公司收入占比、订单和客户数据。",
            risks=["业务占比不足", "订单验证不足", "仅情绪映射风险"],
        ),
    )

    if seed.detail:
        if "capital_summary" in seed.detail:
            response.capital.summary = str(seed.detail["capital_summary"])
        if "price_summary" in seed.detail:
            response.price_position.summary = str(seed.detail["price_summary"])
        if "ma20_position" in seed.detail:
            response.price_position.ma20_position = str(seed.detail["ma20_position"])
        if "ma60_position" in seed.detail:
            response.price_position.ma60_position = str(seed.detail["ma60_position"])
        if "ma120_position" in seed.detail:
            response.price_position.ma120_position = str(seed.detail["ma120_position"])
        if "structure_flags" in seed.detail:
            response.price_position.structure_flags = [str(flag) for flag in seed.detail["structure_flags"]]
        if "invalidation_rules" in seed.detail:
            response.invalidation_rules = [
                InvalidationRuleEvidence(
                    rule_description=str(item.get("rule_description", "")),
                    current_status=item.get("current_status", "not_triggered"),
                    evidence=str(item.get("evidence", "")),
                )
                for item in seed.detail["invalidation_rules"]
            ]
        if "catalysts" in seed.detail:
            response.catalysts = [
                CatalystEvidence(
                    event_name=str(item.get("event_name", "")),
                    event_type=str(item.get("event_type", "")),
                    event_date=date.fromisoformat(str(item.get("event_date", today.isoformat()))),
                    importance_score=float(item.get("importance_score", 0) or 0),
                    expected_impact=str(item.get("expected_impact", "")),
                    is_realized=bool(item.get("is_realized", False)),
                    market_reaction_after_realized=str(item.get("market_reaction_after_realized", "")),
                )
                for item in seed.detail["catalysts"]
            ]

    response.stocks = stocks
    if stocks:
        response.stock_purity = StockPurityEvidence(
            role_type=stocks[0].role_type,
            score=stocks[0].purity_score,
            summary=f"已接入 {len(stocks)} 只真实成分股行情映射，纯度分基于涨跌幅、成交额与板块角色做 v1 估算。",
            risks=stocks[0].risks,
        )

    return response
