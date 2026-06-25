from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


DecisionKind = Literal["opportunity", "risk"]
DecisionSignal = Literal[
    "watch",
    "worth_tracking",
    "pullback_watch",
    "overheated",
    "reduce",
    "data_insufficient",
]


class MainlineMarketDecision(BaseModel):
    as_of: date
    heat_level: Literal["low", "medium", "high", "overheated"]
    lifecycle_stage: Literal["dormant", "starting", "rising", "spreading", "climax", "cooling", "second_wave"]
    summary: str
    risk_appetite: Literal["strong", "medium", "weak"]
    stance: Literal["active", "balanced", "cautious", "defensive"]


class MainlineDecisionCard(BaseModel):
    theme_id: int
    name: str
    kind: DecisionKind
    chain_position: str
    chain_node_ids: list[str]
    lifecycle_stage: str
    score: float
    mainline_score: float
    score_delta_7d: float
    score_delta_30d: float
    signal: DecisionSignal
    signal_label: str
    reason: str
    action: str
    risk_hint: str
    confidence: Literal["low", "medium", "high"]
    evidence_count: int
    stock_role_type: str
    updated_at: date
    evidence_href: str


class MainlineChainNode(BaseModel):
    id: str
    name: str
    heat_change: str
    fund_strength: str
    lifecycle_stage: str
    status: Literal["watch", "starting", "rising", "overheated", "cooling"]
    related_theme_ids: list[int]


class MainlineDataQualityStatus(BaseModel):
    status: Literal["file", "sample_fallback"]
    source_path: str | None
    warnings: list[str]


class MainlineDecisionResponse(BaseModel):
    market: MainlineMarketDecision
    data_quality: MainlineDataQualityStatus
    opportunities: list[MainlineDecisionCard]
    risks: list[MainlineDecisionCard]
    chain_map: list[MainlineChainNode]


class EvidenceScoreItem(BaseModel):
    label: str
    score: float
    evidence: str
    source_level: Literal["S", "A", "B", "C", "D", "E"]


class LifecycleEvidence(BaseModel):
    stage: str
    reason: str
    recent_change: str
    confidence: Literal["low", "medium", "high"]


class ScoreSection(BaseModel):
    summary: str
    items: list[EvidenceScoreItem]


class HeatEvidence(BaseModel):
    current_score: float
    delta_7d: float
    delta_30d: float
    acceleration: str
    source_structure: list[EvidenceScoreItem]


class PricePositionEvidence(BaseModel):
    summary: str
    ma20_position: str
    ma60_position: str
    ma120_position: str
    structure_flags: list[str]


class TransmissionEvidence(BaseModel):
    upstream: str
    downstream_demand: str
    adjacent_themes: list[str]
    current_layer: str
    next_possible_layers: list[str]
    probability: Literal["low", "medium", "high"]
    evidence: str


class ExpectationGapEvidence(BaseModel):
    score: float
    summary: str
    drivers: list[str]


class InvalidationRuleEvidence(BaseModel):
    rule_description: str
    current_status: Literal["not_triggered", "partially_triggered", "triggered"]
    evidence: str


class CatalystEvidence(BaseModel):
    event_name: str
    event_type: str
    event_date: date
    importance_score: float
    expected_impact: str
    is_realized: bool
    market_reaction_after_realized: str


class StockPurityEvidence(BaseModel):
    role_type: str
    score: float
    summary: str
    risks: list[str]


class StockCandidateEvidence(BaseModel):
    code: str
    name: str
    pct_change: float
    turnover_amount: float
    purity_score: float
    role_type: str
    reason: str
    risks: list[str]


class MainlineDecisionDetailResponse(BaseModel):
    theme_id: int
    name: str
    chain_position: str
    kind: DecisionKind
    score: float
    mainline_score: float
    signal: DecisionSignal
    signal_label: str
    action: str
    risk_hint: str
    updated_at: date
    lifecycle: LifecycleEvidence
    fundamentals: ScoreSection
    capital: ScoreSection
    heat: HeatEvidence
    price_position: PricePositionEvidence
    transmission: TransmissionEvidence
    expectation_gap: ExpectationGapEvidence
    invalidation_rules: list[InvalidationRuleEvidence]
    catalysts: list[CatalystEvidence]
    stock_purity: StockPurityEvidence
    stocks: list[StockCandidateEvidence] = Field(default_factory=list)
