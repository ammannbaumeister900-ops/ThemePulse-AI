from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Literal

from app.schemas.mainline_decision import DecisionKind, MainlineMarketDecision
from app.services.mainline_decision_rules import MainlineRuleInput


DataSourceStatus = Literal["file", "sample_fallback"]


@dataclass(frozen=True)
class MainlineDataQuality:
    status: DataSourceStatus
    source_path: str | None
    warnings: list[str]


@dataclass(frozen=True)
class MainlineDecisionSeed:
    theme_id: int
    name: str
    kind: DecisionKind
    chain_position: str
    chain_node_ids: list[str]
    metrics: MainlineRuleInput
    reason: str
    action: str
    risk_hint: str
    confidence: Literal["low", "medium", "high"]
    evidence_count: int
    stock_role_type: str
    evidence_href: str
    stocks: list[dict] = field(default_factory=list)
    detail: dict = field(default_factory=dict)


@dataclass(frozen=True)
class MainlineSource:
    market: MainlineMarketDecision
    records: list[MainlineDecisionSeed]
    quality: MainlineDataQuality


def default_data_path() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "mainline_signals.json"


def load_mainline_source(path: Path | None = None) -> MainlineSource:
    selected_path = path or Path(os.getenv("MAINLINE_DATA_PATH") or default_data_path())
    if selected_path.exists():
        return _load_json_source(selected_path)
    source = _sample_source()
    return MainlineSource(
        market=source.market,
        records=source.records,
        quality=MainlineDataQuality(
            status="sample_fallback",
            source_path=str(selected_path),
            warnings=[f"未找到真实数据文件 {selected_path}，当前使用样例数据。"],
        ),
    )


def _load_json_source(path: Path) -> MainlineSource:
    payload = json.loads(path.read_text(encoding="utf-8"))
    market_payload = payload.get("market", {})
    market = MainlineMarketDecision(
        as_of=date.fromisoformat(market_payload.get("as_of", date.today().isoformat())),
        heat_level=market_payload.get("heat_level", "medium"),
        lifecycle_stage=market_payload.get("lifecycle_stage", "starting"),
        summary=market_payload.get("summary", "外部数据源已接入，主线判断等待补充摘要。"),
        risk_appetite=market_payload.get("risk_appetite", "medium"),
        stance=market_payload.get("stance", "balanced"),
    )
    records = [_record_from_payload(item) for item in payload.get("records", [])]
    return MainlineSource(
        market=market,
        records=records,
        quality=MainlineDataQuality(status="file", source_path=str(path), warnings=[]),
    )


def _record_from_payload(item: dict) -> MainlineDecisionSeed:
    metrics_payload = item.get("metrics", {})
    return MainlineDecisionSeed(
        theme_id=int(item["theme_id"]),
        name=str(item["name"]),
        kind=item.get("kind", "opportunity"),
        chain_position=str(item.get("chain_position", "")),
        chain_node_ids=[str(node_id) for node_id in item.get("chain_node_ids", [])],
        metrics=MainlineRuleInput(**metrics_payload),
        reason=str(item.get("reason", "数据已接入，判断理由待补充。")),
        action=str(item.get("action", "继续观察。")),
        risk_hint=str(item.get("risk_hint", "数据仍需验证。")),
        confidence=item.get("confidence", "low"),
        evidence_count=int(item.get("evidence_count", 0)),
        stock_role_type=str(item.get("stock_role_type", "待验证")),
        evidence_href=str(item.get("evidence_href", f"/themes/{item['theme_id']}")),
        stocks=list(item.get("stocks", [])),
        detail=dict(item.get("detail", {})),
    )


def _sample_source() -> MainlineSource:
    today = date(2026, 6, 20)
    return MainlineSource(
        market=MainlineMarketDecision(
            as_of=today,
            heat_level="high",
            lifecycle_stage="spreading",
            summary="AI硬件主线仍处扩散期，部分高位光模块后排股拥挤；资金正在向MLCC、PCB/CCL、液冷材料等上游环节传导。",
            risk_appetite="medium",
            stance="balanced",
        ),
        records=[
            MainlineDecisionSeed(
                theme_id=101,
                name="MLCC上游材料",
                kind="opportunity",
                chain_position="AI服务器 → 被动元件/MLCC → 陶瓷粉体/电极材料",
                chain_node_ids=["mlcc", "materials"],
                metrics=MainlineRuleInput(
                    fundamental_score=84,
                    fund_score=62,
                    heat_score=32,
                    heat_delta_7d=18,
                    expectation_gap_score=86,
                    transmission_score=72,
                    overseas_mapping_score=70,
                    catalyst_score=70,
                    price_position_score=38,
                ),
                reason="AI服务器带动高端MLCC需求提升，MLCC热度已扩散，但上游材料端尚未充分交易。",
                action="重点跟踪，等待低位放量或回调企稳。",
                risk_hint="需验证相关公司业务占比和订单弹性。",
                confidence="medium",
                evidence_count=4,
                stock_role_type="核心受益股",
                evidence_href="/themes/101",
            ),
            MainlineDecisionSeed(
                theme_id=102,
                name="液冷导热材料",
                kind="opportunity",
                chain_position="AI服务器 → 液冷散热 → 导热材料",
                chain_node_ids=["cooling", "materials"],
                metrics=MainlineRuleInput(
                    fundamental_score=68,
                    fund_score=64,
                    heat_score=54,
                    heat_delta_7d=22,
                    expectation_gap_score=58,
                    transmission_score=66,
                    overseas_mapping_score=55,
                    catalyst_score=60,
                    price_position_score=52,
                    leader_strength_score=62,
                ),
                reason="高功率机柜渗透率提升，资金从液冷设备向材料端扩散，当前热度仍未极端。",
                action="观察放量确认，优先筛选业务纯度高的标的。",
                risk_hint="若云厂商CAPEX下修，需求弹性会被压缩。",
                confidence="medium",
                evidence_count=3,
                stock_role_type="弹性股",
                evidence_href="/themes/102",
            ),
            MainlineDecisionSeed(
                theme_id=201,
                name="高位光模块后排股",
                kind="risk",
                chain_position="AI服务器 → 光模块/CPO",
                chain_node_ids=["optical"],
                metrics=MainlineRuleInput(
                    fundamental_score=35,
                    fund_score=44,
                    heat_score=94,
                    heat_delta_7d=31,
                    crowding_score=86,
                    invalidation_score=29.5,
                    fund_outflow_score=34,
                    catalyst_realization_score=62,
                    low_purity_hype_score=82,
                    leader_stalling_score=70,
                ),
                reason="热度处于高位，后排低纯度标的补涨明显，龙头出现放量滞涨。",
                action="避免追高，已有持仓考虑分批止盈。",
                risk_hint="若龙头跌破20日线，视为主线退潮信号。",
                confidence="high",
                evidence_count=5,
                stock_role_type="低纯度概念股",
                evidence_href="/themes/201",
            ),
            MainlineDecisionSeed(
                theme_id=202,
                name="低纯度AI应用概念股",
                kind="risk",
                chain_position="AI应用 → 情绪映射",
                chain_node_ids=["application"],
                metrics=MainlineRuleInput(
                    fundamental_score=38,
                    fund_score=36,
                    heat_score=58,
                    heat_delta_7d=20,
                    crowding_score=48,
                    invalidation_score=72,
                    fund_outflow_score=42,
                    catalyst_realization_score=50,
                    low_purity_hype_score=86,
                ),
                reason="媒体讨论度升高，但缺少订单、收入占比和利润弹性证据。",
                action="降低仓位，等待基本面验证后再评估。",
                risk_hint="若催化剂兑现后股价不涨，风险评分继续上调。",
                confidence="medium",
                evidence_count=2,
                stock_role_type="伪概念/仅情绪映射",
                evidence_href="/themes/202",
            ),
        ],
        quality=MainlineDataQuality(status="sample_fallback", source_path=None, warnings=[]),
    )
