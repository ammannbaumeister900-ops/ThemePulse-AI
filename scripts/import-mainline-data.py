from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from io import StringIO
from pathlib import Path
from typing import Any

os.environ.setdefault("NO_PROXY", "*")
os.environ.setdefault("no_proxy", "*")

import akshare as ak
import pandas as pd
import requests


AI_KEYWORDS = (
    "AI",
    "AIPC",
    "人工智能",
    "算力",
    "服务器",
    "数据中心",
    "CPO",
    "光模块",
    "液冷",
    "PCB",
    "CCL",
    "半导体",
    "芯片",
    "GPU",
    "存储",
    "机器人",
    "智能",
    "云计算",
    "边缘计算",
    "英伟达",
    "华为昇腾",
    "铜缆",
    "高速连接",
    "消费电子",
)

CHAIN_RULES = (
    ("compute", "算力/AI芯片", ("算力", "GPU", "芯片", "半导体", "华为昇腾", "英伟达")),
    ("server", "AI服务器/数据中心", ("服务器", "数据中心", "云计算")),
    ("optical", "光模块/CPO/高速连接", ("CPO", "光模块", "铜缆", "高速连接")),
    ("pcb", "PCB/CCL", ("PCB", "CCL")),
    ("cooling", "液冷散热", ("液冷", "散热")),
    ("application", "AI应用/智能终端", ("AI应用", "人工智能", "智能", "AI PC", "AIPC", "消费电子")),
    ("robotics", "机器人", ("机器人",)),
    ("storage", "存储", ("存储",)),
)


@dataclass
class ThemeRaw:
    name: str
    source_type: str
    event: str
    leader: str
    stock_count: float
    pct_7d: float
    pct_30d: float
    latest_turnover: float
    net_inflow: float | None
    up_ratio: float | None
    event_date: date | None
    stocks: list[dict[str, Any]] = field(default_factory=list)


def _safe_float(value: Any, default: float = 0.0) -> float:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return default
    text = str(value).replace(",", "").replace("%", "").strip()
    if not text or text == "--":
        return default
    try:
        return float(text)
    except ValueError:
        return default


def _parse_cn_amount(value: Any) -> float:
    text = str(value or "").replace(",", "").strip()
    if not text or text == "--":
        return 0.0
    multiplier = 1.0
    if text.endswith("亿"):
        multiplier = 100000000.0
        text = text[:-1]
    elif text.endswith("万"):
        multiplier = 10000.0
        text = text[:-1]
    return _safe_float(text) * multiplier


def _fetch_ths_constituents(source_type: str, code: str | None) -> list[dict[str, Any]]:
    if not code:
        return []
    prefix = "gn" if source_type == "concept" else "thshy"
    url = f"https://q.10jqka.com.cn/{prefix}/detail/code/{code}/"
    try:
        response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        response.raise_for_status()
        tables = pd.read_html(StringIO(response.text))
    except Exception:
        return []
    if not tables:
        return []

    records: list[dict[str, Any]] = []
    for _, row in tables[0].head(8).iterrows():
        code_value = str(row.get("代码") or "").strip()
        name = str(row.get("名称") or "").strip()
        if not code_value or not name:
            continue
        records.append(
            {
                "code": code_value.zfill(6),
                "name": name,
                "pct_change": _safe_float(row.get("涨跌幅(%)")),
                "turnover_amount": _parse_cn_amount(row.get("成交额")),
            }
        )
    return records


def _parse_date(value: Any) -> date | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    try:
        return pd.to_datetime(value).date()
    except Exception:
        return None


def _matches_ai_chain(name: str, event: str = "") -> bool:
    text = f"{name} {event}".upper()
    return any(keyword.upper() in text for keyword in AI_KEYWORDS)


def _history_pct(df: pd.DataFrame, days: int) -> float:
    if df.empty or "收盘价" not in df.columns:
        return 0.0
    closes = [float(item) for item in df["收盘价"].dropna().tolist()]
    if len(closes) < 2:
        return 0.0
    start = closes[max(0, len(closes) - days - 1)]
    if start == 0:
        return 0.0
    return ((closes[-1] / start) - 1) * 100


def _latest_turnover(df: pd.DataFrame) -> float:
    if df.empty or "成交额" not in df.columns:
        return 0.0
    return _safe_float(df["成交额"].dropna().iloc[-1] if not df["成交额"].dropna().empty else 0)


def _fetch_index_history(source_type: str, name: str, start: date, end: date) -> pd.DataFrame:
    start_text = start.strftime("%Y%m%d")
    end_text = end.strftime("%Y%m%d")
    if source_type == "concept":
        return ak.stock_board_concept_index_ths(symbol=name, start_date=start_text, end_date=end_text)
    return ak.stock_board_industry_index_ths(symbol=name, start_date=start_text, end_date=end_text)


def _fetch_concepts(start: date, end: date) -> list[ThemeRaw]:
    summary = ak.stock_board_concept_summary_ths()
    name_df = ak.stock_board_concept_name_ths()
    code_map = {
        str(row.get("name") or row.get("名称") or "").strip(): str(row.get("code") or row.get("代码") or "").strip()
        for _, row in name_df.iterrows()
    }
    rows: list[ThemeRaw] = []
    for _, row in summary.iterrows():
        name = str(row.get("概念名称") or "").strip()
        event = str(row.get("驱动事件") or "").strip()
        if not name or not _matches_ai_chain(name, event):
            continue
        try:
            history = _fetch_index_history("concept", name, start, end)
        except Exception:
            history = pd.DataFrame()
        rows.append(
            ThemeRaw(
                name=name,
                source_type="concept",
                event=event,
                leader=str(row.get("龙头股") or "").strip(),
                stock_count=_safe_float(row.get("成分股数量")),
                pct_7d=_history_pct(history, 7),
                pct_30d=_history_pct(history, 30),
                latest_turnover=_latest_turnover(history),
                net_inflow=None,
                up_ratio=None,
                stocks=_fetch_ths_constituents("concept", code_map.get(name)),
                event_date=_parse_date(row.get("日期")),
            )
        )
    return rows


def _fetch_industries(start: date, end: date) -> list[ThemeRaw]:
    summary = ak.stock_board_industry_summary_ths()
    name_df = ak.stock_board_industry_name_ths()
    code_map = {
        str(row.get("name") or row.get("名称") or "").strip(): str(row.get("code") or row.get("代码") or "").strip()
        for _, row in name_df.iterrows()
    }
    rows: list[ThemeRaw] = []
    for _, row in summary.iterrows():
        name = str(row.get("板块") or "").strip()
        if not name or not _matches_ai_chain(name):
            continue
        try:
            history = _fetch_index_history("industry", name, start, end)
        except Exception:
            history = pd.DataFrame()
        up = _safe_float(row.get("上涨家数"))
        down = _safe_float(row.get("下跌家数"))
        rows.append(
            ThemeRaw(
                name=name,
                source_type="industry",
                event="同花顺行业板块实时摘要",
                leader=str(row.get("领涨股") or "").strip(),
                stock_count=up + down,
                pct_7d=_history_pct(history, 7) or _safe_float(row.get("涨跌幅")),
                pct_30d=_history_pct(history, 30),
                latest_turnover=_latest_turnover(history) or _safe_float(row.get("总成交额")) * 100000000,
                net_inflow=_safe_float(row.get("净流入")) * 100000000,
                up_ratio=(up / (up + down)) if (up + down) else None,
                stocks=_fetch_ths_constituents("industry", code_map.get(name)),
                event_date=None,
            )
        )
    return rows


def _percentile(values: list[float], value: float) -> float:
    if not values:
        return 50.0
    below = sum(1 for item in values if item <= value)
    return round((below / len(values)) * 100, 1)


def _clamp(value: float) -> float:
    return round(max(0.0, min(100.0, value)), 1)


def _chain_nodes(name: str) -> list[str]:
    nodes = [node_id for node_id, _, keywords in CHAIN_RULES if any(key.upper() in name.upper() for key in keywords)]
    return nodes or ["application"]


def _chain_position(nodes: list[str]) -> str:
    names = {node_id: label for node_id, label, _ in CHAIN_RULES}
    return "AI产业链 -> " + " / ".join(names.get(node, node) for node in nodes)


def _stock_role(stock: dict[str, Any], rank: int) -> str:
    if rank == 0:
        return "核心受益股"
    if _safe_float(stock.get("turnover_amount")) >= 100000000:
        return "中军股"
    if _safe_float(stock.get("pct_change")) >= 5:
        return "弹性股"
    return "待验证成分股"


def _stock_purity(stock: dict[str, Any], rank: int) -> float:
    pct_score = min(max(_safe_float(stock.get("pct_change")) * 6, 0), 30)
    turnover_score = min(_safe_float(stock.get("turnover_amount")) / 100000000 * 12, 35)
    rank_score = max(25 - rank * 4, 5)
    return _clamp(35 + pct_score + turnover_score + rank_score)


def _build_stocks(raw: ThemeRaw) -> list[dict[str, Any]]:
    ranked = sorted(raw.stocks, key=lambda item: _safe_float(item.get("turnover_amount")), reverse=True)
    records: list[dict[str, Any]] = []
    for rank, stock in enumerate(ranked[:8]):
        role = _stock_role(stock, rank)
        records.append(
            {
                "code": str(stock.get("code") or stock.get("symbol") or ""),
                "name": str(stock.get("name") or ""),
                "pct_change": round(_safe_float(stock.get("pct_change")), 2),
                "turnover_amount": round(_safe_float(stock.get("turnover_amount")), 2),
                "purity_score": _stock_purity(stock, rank),
                "role_type": role,
                "reason": f"{raw.name}真实成分股行情映射；角色按成交额、涨跌幅和排序估算为{role}。",
                "risks": ["业务收入占比、订单和客户质量仍需公告/财报验证"],
            }
        )
    return records


def _build_detail(raw: ThemeRaw, stocks: list[dict[str, Any]]) -> dict[str, Any]:
    leaders = [stock["name"] for stock in stocks[:3] if stock["name"]]
    ma_text = "高于中期均线" if raw.pct_30d >= 0 else "低于中期均线，等待企稳"
    return {
        "capital_summary": (
            f"板块最新成交额约 {raw.latest_turnover / 100000000:.1f} 亿元；"
            f"已映射 {len(stocks)} 只成分股，头部样本：{', '.join(leaders) or raw.leader or '待确认'}。"
        ),
        "price_summary": f"近7日指数变化 {raw.pct_7d:.1f}%，近30日变化 {raw.pct_30d:.1f}%，用于判断中线位置而非日内交易。",
        "ma20_position": "强于20日趋势" if raw.pct_7d >= 0 else "弱于20日趋势",
        "ma60_position": ma_text,
        "ma120_position": ma_text,
        "structure_flags": [
            "放量突破" if raw.pct_7d >= 5 else "温和震荡",
            "成交额居前" if raw.latest_turnover >= 10000000000 else "成交额待放大",
            "成分股映射已接入" if stocks else "成分股映射待补充",
        ],
        "invalidation_rules": [
            {
                "rule_description": "板块成交额连续回落",
                "current_status": "not_triggered" if raw.latest_turnover > 0 else "partially_triggered",
                "evidence": "当前导入记录仍有可用成交额，后续需跟踪连续性。",
            },
            {
                "rule_description": "成分股业务纯度不足",
                "current_status": "partially_triggered",
                "evidence": "当前纯度为行情与角色 v1 估算，仍需公告、财报和订单验证。",
            },
        ],
        "catalysts": [
            {
                "event_name": raw.event or f"{raw.name}后续产业数据更新",
                "event_type": "行业数据",
                "event_date": (date.today() + timedelta(days=14)).isoformat(),
                "importance_score": _clamp(55 + raw.pct_7d),
                "expected_impact": "验证板块热度能否转化为基本面或订单证据。",
                "is_realized": False,
                "market_reaction_after_realized": "未兑现",
            }
        ],
    }


def _build_record(theme_id: int, raw: ThemeRaw, heat_values: list[float], turnover_values: list[float]) -> dict[str, Any]:
    heat_rank = _percentile(heat_values, raw.pct_7d)
    turnover_rank = _percentile(turnover_values, raw.latest_turnover)
    heat_score = _clamp(heat_rank * 0.55 + turnover_rank * 0.45)
    fund_score = _clamp(55 + turnover_rank * 0.35 + max(raw.net_inflow or 0, 0) / 100000000)
    relevance_score = 80 if _matches_ai_chain(raw.name) else 60
    fundamental_score = _clamp(relevance_score + min(raw.stock_count, 120) / 12)
    expectation_gap = _clamp(95 - heat_score * 0.65)
    catalyst_score = 72 if raw.event and raw.event != "--" else 50
    if raw.event_date and (date.today() - raw.event_date).days <= 180:
        catalyst_score += 8
    crowding_score = _clamp(max(heat_score, raw.pct_30d * 2.5))
    invalidation_score = 68 if raw.pct_7d <= -5 else 24
    fund_outflow_score = 68 if (raw.net_inflow or 0) < 0 and heat_score >= 70 else 28
    nodes = _chain_nodes(raw.name)
    kind = "risk" if heat_score >= 82 and (raw.pct_30d >= 15 or fund_outflow_score >= 60) else "opportunity"
    if raw.pct_7d <= -5 and heat_score >= 65:
        kind = "risk"

    metrics = {
        "fundamental_score": fundamental_score,
        "fund_score": fund_score,
        "heat_score": heat_score,
        "heat_delta_7d": round(raw.pct_7d, 1),
        "heat_delta_30d": round(raw.pct_30d, 1),
        "expectation_gap_score": expectation_gap,
        "transmission_score": _clamp(60 + len(nodes) * 8),
        "overseas_mapping_score": 65 if any(node in nodes for node in ("compute", "optical", "server")) else 50,
        "catalyst_score": _clamp(catalyst_score),
        "price_position_score": _clamp(50 + raw.pct_30d * 1.5),
        "crowding_score": crowding_score,
        "invalidation_score": invalidation_score,
        "fund_outflow_score": fund_outflow_score,
        "catalyst_realization_score": 50 if raw.event else 35,
        "low_purity_hype_score": _clamp(45 + heat_score * 0.35 if raw.stock_count >= 300 else 35),
        "leader_strength_score": _clamp(55 + max(raw.pct_7d, 0) * 2),
        "leader_stalling_score": 72 if raw.pct_7d < -3 else 35,
    }

    reason = (
        f"同花顺{('概念' if raw.source_type == 'concept' else '行业')}真实数据："
        f"近7日指数变化{raw.pct_7d:.1f}%，近30日{raw.pct_30d:.1f}%，"
        f"最新成交额{raw.latest_turnover / 100000000:.1f}亿元。"
    )
    if raw.event:
        reason += f" 驱动事件：{raw.event}"

    stocks = _build_stocks(raw)
    return {
        "theme_id": theme_id,
        "name": raw.name,
        "kind": kind,
        "chain_position": _chain_position(nodes),
        "chain_node_ids": nodes,
        "metrics": metrics,
        "reason": reason,
        "action": "跟踪指数强度、成交额延续性和龙头股反馈。" if kind == "opportunity" else "避免追高，等待热度回落或资金重新确认。",
        "risk_hint": "该导入使用板块层真实行情，个股业务纯度仍需在详情研究中补充验证。",
        "confidence": "medium" if raw.latest_turnover > 0 else "low",
        "evidence_count": 4 if raw.event else 3,
        "stock_role_type": f"板块信号；龙头股：{raw.leader or '待确认'}",
        "evidence_href": f"/themes/{theme_id}",
        "stocks": stocks,
        "detail": _build_detail(raw, stocks),
    }


def build_payload(max_themes: int | None = None) -> dict[str, Any]:
    end = date.today()
    start = end - timedelta(days=45)
    rows = _fetch_concepts(start, end) + _fetch_industries(start, end)
    rows = [row for row in rows if row.latest_turnover > 0 or abs(row.pct_7d) > 0 or row.event]
    rows.sort(key=lambda item: (item.latest_turnover, item.stock_count), reverse=True)
    if max_themes:
        rows = rows[:max_themes]

    heat_values = [row.pct_7d for row in rows]
    turnover_values = [row.latest_turnover for row in rows]
    records = [_build_record(1000 + index, row, heat_values, turnover_values) for index, row in enumerate(rows, start=1)]

    avg_heat = sum(record["metrics"]["heat_score"] for record in records) / len(records) if records else 0
    heat_level = "overheated" if avg_heat >= 82 else "high" if avg_heat >= 65 else "medium" if avg_heat >= 40 else "low"
    lifecycle = "spreading" if avg_heat >= 65 else "rising" if avg_heat >= 45 else "starting"
    return {
        "market": {
            "as_of": end.isoformat(),
            "heat_level": heat_level,
            "lifecycle_stage": lifecycle,
            "summary": f"已导入同花顺真实板块数据，共识别 {len(records)} 个 AI 产业链相关主题；当前平均热度分 {avg_heat:.1f}。",
            "risk_appetite": "medium" if avg_heat < 82 else "weak",
            "stance": "balanced" if avg_heat < 82 else "cautious",
        },
        "records": records,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Import real AI mainline signals from AkShare/THS.")
    parser.add_argument("--output", default="backend/data/mainline_signals.json")
    parser.add_argument("--max-themes", type=int, default=0, help="0 means no limit.")
    args = parser.parse_args()

    payload = build_payload(max_themes=args.max_themes or None)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {len(payload['records'])} records to {output}")


if __name__ == "__main__":
    main()
