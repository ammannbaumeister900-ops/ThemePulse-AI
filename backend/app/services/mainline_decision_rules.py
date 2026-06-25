from __future__ import annotations

from dataclasses import dataclass

from app.schemas.mainline_decision import DecisionSignal


def _clamp_score(value: float) -> float:
    return max(0.0, min(100.0, round(value, 1)))


@dataclass(frozen=True)
class MainlineRuleInput:
    fundamental_score: float = 0
    fund_score: float = 0
    heat_score: float = 0
    heat_delta_7d: float = 0
    heat_delta_30d: float = 0
    expectation_gap_score: float = 0
    transmission_score: float = 0
    overseas_mapping_score: float = 0
    catalyst_score: float = 0
    price_position_score: float = 0
    crowding_score: float = 0
    invalidation_score: float = 0
    fund_outflow_score: float = 0
    catalyst_realization_score: float = 0
    low_purity_hype_score: float = 0
    leader_strength_score: float = 0
    leader_stalling_score: float = 0
    pullback_score: float = 0
    volume_contraction_score: float = 0


def calculate_opportunity_score(metrics: MainlineRuleInput) -> float:
    overheating_penalty = max(0.0, metrics.heat_score - 75) * 0.45
    price_penalty = max(0.0, metrics.price_position_score - 80) * 0.25
    score = (
        metrics.fundamental_score * 0.30
        + metrics.fund_score * 0.25
        + metrics.expectation_gap_score * 0.20
        + metrics.transmission_score * 0.10
        + metrics.overseas_mapping_score * 0.10
        + metrics.catalyst_score * 0.05
        - overheating_penalty
        - price_penalty
    )
    return _clamp_score(score)


def calculate_risk_score(metrics: MainlineRuleInput) -> float:
    score = (
        metrics.heat_score * 0.25
        + metrics.crowding_score * 0.25
        + metrics.invalidation_score * 0.20
        + metrics.fund_outflow_score * 0.15
        + metrics.catalyst_realization_score * 0.10
        + metrics.low_purity_hype_score * 0.05
    )

    if metrics.heat_score >= 85 and metrics.fundamental_score < 50:
        score += 12
    if metrics.leader_stalling_score >= 70 and metrics.crowding_score >= 70:
        score += 10

    return _clamp_score(score)


def calculate_mainline_score(metrics: MainlineRuleInput) -> float:
    heat_trend_score = (metrics.heat_score * 0.55) + (max(metrics.heat_delta_30d, 0) * 0.45)
    score = (
        metrics.fundamental_score * 0.35
        + metrics.fund_score * 0.25
        + heat_trend_score * 0.15
        + metrics.transmission_score * 0.10
        + metrics.overseas_mapping_score * 0.10
        + metrics.catalyst_score * 0.05
    )
    return _clamp_score(score)


def classify_lifecycle_stage(metrics: MainlineRuleInput) -> str:
    if _is_second_wave(metrics):
        return "二波期"
    if metrics.invalidation_score >= 70 or metrics.fund_outflow_score >= 75:
        return "退潮期"
    if metrics.heat_score >= 85 or (metrics.crowding_score >= 75 and metrics.leader_stalling_score >= 65):
        return "高潮期"
    if metrics.heat_score >= 65 or metrics.low_purity_hype_score >= 65:
        return "扩散期"
    if metrics.heat_delta_7d >= 15 and metrics.fund_score >= 55 and metrics.leader_strength_score >= 55:
        return "启动期"
    if metrics.fundamental_score >= 70 and metrics.heat_score <= 45:
        return "潜伏期"
    return "观察期"


def classify_signal(metrics: MainlineRuleInput) -> DecisionSignal:
    if metrics.fundamental_score <= 0 and metrics.fund_score <= 0 and metrics.heat_score <= 0:
        return "data_insufficient"
    if _is_second_wave(metrics):
        return "pullback_watch"
    if metrics.crowding_score >= 80 and metrics.leader_stalling_score >= 75:
        return "overheated"
    if calculate_risk_score(metrics) >= 78:
        return "overheated"
    if metrics.invalidation_score >= 70:
        return "reduce"
    if _is_starting_signal(metrics):
        return "watch"
    if _is_latent_opportunity(metrics):
        return "worth_tracking"
    return "data_insufficient"


def _is_latent_opportunity(metrics: MainlineRuleInput) -> bool:
    return (
        metrics.fundamental_score >= 70
        and metrics.heat_score <= 50
        and metrics.expectation_gap_score >= 65
        and metrics.catalyst_score >= 55
    )


def _is_starting_signal(metrics: MainlineRuleInput) -> bool:
    return (
        metrics.heat_delta_7d >= 15
        and metrics.heat_score < 80
        and metrics.fund_score >= 55
        and metrics.leader_strength_score >= 55
        and metrics.fundamental_score >= 55
        and metrics.price_position_score <= 80
    )


def _is_second_wave(metrics: MainlineRuleInput) -> bool:
    return (
        metrics.pullback_score >= 60
        and metrics.volume_contraction_score >= 55
        and metrics.leader_strength_score >= 60
        and metrics.invalidation_score <= 35
        and metrics.fund_outflow_score <= 35
        and metrics.catalyst_score >= 55
    )
