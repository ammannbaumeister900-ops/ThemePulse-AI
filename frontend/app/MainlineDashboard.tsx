"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

import { MainlineDecisionCard, MainlineDecisionResponse } from "@/lib/types";

const heatLabels: Record<MainlineDecisionResponse["market"]["heat_level"], string> = {
  low: "低",
  medium: "中",
  high: "高",
  overheated: "过热"
};

const stageLabels: Record<MainlineDecisionResponse["market"]["lifecycle_stage"], string> = {
  dormant: "潜伏",
  starting: "启动",
  rising: "主升",
  spreading: "扩散",
  climax: "高潮",
  cooling: "退潮",
  second_wave: "二波"
};

const stanceLabels: Record<MainlineDecisionResponse["market"]["stance"], string> = {
  active: "积极",
  balanced: "均衡",
  cautious: "谨慎",
  defensive: "防守"
};

const appetiteLabels: Record<MainlineDecisionResponse["market"]["risk_appetite"], string> = {
  strong: "强",
  medium: "中",
  weak: "弱"
};

const confidenceLabels: Record<MainlineDecisionCard["confidence"], string> = {
  low: "低",
  medium: "中",
  high: "高"
};

type ViewMode = "all" | "opportunity" | "risk";
type DeltaMode = "7d" | "30d";

function uniqueValues(values: string[]): string[] {
  return Array.from(new Set(values)).filter(Boolean);
}

export function MainlineDashboard({ data }: { data: MainlineDecisionResponse }) {
  const allCards = useMemo(() => [...data.opportunities, ...data.risks], [data.opportunities, data.risks]);
  const [viewMode, setViewMode] = useState<ViewMode>("all");
  const [deltaMode, setDeltaMode] = useState<DeltaMode>("7d");
  const [selectedNodeId, setSelectedNodeId] = useState("all");
  const [selectedStage, setSelectedStage] = useState("all");
  const [selectedConfidence, setSelectedConfidence] = useState("all");
  const [selectedRole, setSelectedRole] = useState("all");
  const [minScore, setMinScore] = useState(0);
  const [minMainlineScore, setMinMainlineScore] = useState(0);

  const stages = uniqueValues(allCards.map((card) => card.lifecycle_stage));
  const roles = uniqueValues(allCards.map((card) => card.stock_role_type));

  const filteredCards = allCards.filter((card) => {
    if (viewMode !== "all" && card.kind !== viewMode) return false;
    if (selectedNodeId !== "all" && !card.chain_node_ids.includes(selectedNodeId)) return false;
    if (selectedStage !== "all" && card.lifecycle_stage !== selectedStage) return false;
    if (selectedConfidence !== "all" && card.confidence !== selectedConfidence) return false;
    if (selectedRole !== "all" && card.stock_role_type !== selectedRole) return false;
    if (card.score < minScore) return false;
    if (card.mainline_score < minMainlineScore) return false;
    return true;
  });

  const opportunities = filteredCards.filter((card) => card.kind === "opportunity");
  const risks = filteredCards.filter((card) => card.kind === "risk");

  function resetFilters() {
    setViewMode("all");
    setDeltaMode("7d");
    setSelectedNodeId("all");
    setSelectedStage("all");
    setSelectedConfidence("all");
    setSelectedRole("all");
    setMinScore(0);
    setMinMainlineScore(0);
  }

  return (
    <main className="min-h-screen bg-[#07111f] p-4 text-slate-100">
      <header className="mb-4 border-b border-slate-800 pb-4">
        <p className="text-xs uppercase text-cyan-300/80">AI Mainline Decisions</p>
        <div className="mt-2 flex flex-wrap items-end justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-white">AI主线决策看板</h1>
            <p className="mt-2 max-w-4xl text-sm leading-6 text-slate-400">{data.market.summary}</p>
          </div>
          <p className="text-sm text-slate-500">数据日 {data.market.as_of}</p>
        </div>
        <DataQualityBanner data={data} />
      </header>

      <section className="mb-4 grid gap-3 text-sm md:grid-cols-4">
        <Metric label="总热度" value={heatLabels[data.market.heat_level]} tone="cyan" />
        <Metric label="主线阶段" value={stageLabels[data.market.lifecycle_stage]} />
        <Metric label="风险偏好" value={appetiteLabels[data.market.risk_appetite]} />
        <Metric label="仓位倾向" value={stanceLabels[data.market.stance]} />
      </section>

      <section className="mb-4 rounded border border-slate-800 bg-slate-950/70 p-3">
        <div className="grid gap-3 md:grid-cols-4 lg:grid-cols-7">
          <Control label="看板">
            <select value={viewMode} onChange={(event) => setViewMode(event.target.value as ViewMode)} className="control-select">
              <option value="all">全部</option>
              <option value="opportunity">只看启动机会</option>
              <option value="risk">只看过热风险</option>
            </select>
          </Control>
          <Control label="产业链环节">
            <select value={selectedNodeId} onChange={(event) => setSelectedNodeId(event.target.value)} className="control-select">
              <option value="all">全部</option>
              {data.chain_map.map((node) => (
                <option key={node.id} value={node.id}>{node.name}</option>
              ))}
            </select>
          </Control>
          <Control label="生命周期">
            <select value={selectedStage} onChange={(event) => setSelectedStage(event.target.value)} className="control-select">
              <option value="all">全部</option>
              {stages.map((stage) => (
                <option key={stage} value={stage}>{stage}</option>
              ))}
            </select>
          </Control>
          <Control label="置信度">
            <select value={selectedConfidence} onChange={(event) => setSelectedConfidence(event.target.value)} className="control-select">
              <option value="all">全部</option>
              <option value="high">高</option>
              <option value="medium">中</option>
              <option value="low">低</option>
            </select>
          </Control>
          <Control label="股票角色">
            <select value={selectedRole} onChange={(event) => setSelectedRole(event.target.value)} className="control-select">
              <option value="all">全部</option>
              {roles.map((role) => (
                <option key={role} value={role}>{role}</option>
              ))}
            </select>
          </Control>
          <Control label="最低卡片评分">
            <input type="number" min={0} max={100} value={minScore} onChange={(event) => setMinScore(Number(event.target.value))} className="control-select" />
          </Control>
          <Control label="最低主线强度">
            <input type="number" min={0} max={100} value={minMainlineScore} onChange={(event) => setMinMainlineScore(Number(event.target.value))} className="control-select" />
          </Control>
        </div>
        <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex gap-2 text-xs">
            <button onClick={() => setDeltaMode("7d")} className={deltaMode === "7d" ? "mode-active" : "mode-button"}>近7日变化</button>
            <button onClick={() => setDeltaMode("30d")} className={deltaMode === "30d" ? "mode-active" : "mode-button"}>近30日变化</button>
          </div>
          <button onClick={resetFilters} className="rounded border border-slate-700 px-3 py-1.5 text-xs text-slate-300 transition hover:bg-slate-800">重置筛选</button>
        </div>
      </section>

      <section className="grid gap-4 lg:grid-cols-2">
        <DecisionColumn title="启动迹象 / 值得埋伏" tone="opportunity" items={opportunities} deltaMode={deltaMode} />
        <DecisionColumn title="过热风险 / 考虑减仓" tone="risk" items={risks} deltaMode={deltaMode} />
      </section>

      <section className="mt-4">
        <div className="mb-3 flex items-center justify-between gap-3">
          <h2 className="text-lg font-semibold text-white">主线轮动地图</h2>
          <span className="text-xs text-slate-500">点击节点筛选相关卡片</span>
        </div>
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5">
          {data.chain_map.map((node) => (
            <button key={node.id} onClick={() => setSelectedNodeId(node.id)} className={`rounded border p-3 text-left transition ${selectedNodeId === node.id ? "border-cyan-400 bg-cyan-500/10" : "border-slate-800 bg-slate-950/70 hover:border-slate-600"}`}>
              <p className="font-medium text-white">{node.name}</p>
              <p className="mt-2 text-xs text-slate-500">热度 {node.heat_change}</p>
              <p className="mt-1 text-xs text-slate-500">资金 {node.fund_strength}</p>
              <p className="mt-1 text-xs text-slate-400">{node.lifecycle_stage}</p>
            </button>
          ))}
        </div>
      </section>
    </main>
  );
}

function DataQualityBanner({ data }: { data: MainlineDecisionResponse }) {
  const isFile = data.data_quality.status === "file";
  return (
    <div className={`mt-3 rounded border px-3 py-2 text-xs ${isFile ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-100" : "border-amber-500/30 bg-amber-500/10 text-amber-100"}`}>
      {isFile ? (
        <span>数据源：{data.data_quality.source_path}</span>
      ) : (
        <span>{data.data_quality.warnings[0] || "当前使用样例数据，真实数据尚未接入。"}</span>
      )}
    </div>
  );
}

function Metric({ label, value, tone = "slate" }: { label: string; value: string; tone?: "cyan" | "slate" }) {
  const className = tone === "cyan" ? "border-cyan-500/20 bg-cyan-500/10" : "border-slate-700 bg-slate-900/70";
  return (
    <div className={`rounded border px-3 py-3 ${className}`}>
      <p className="text-xs text-slate-400">{label}</p>
      <p className="mt-1 font-semibold text-white">{value}</p>
    </div>
  );
}

function Control({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <label className="min-w-0 text-xs text-slate-400">
      <span>{label}</span>
      <div className="mt-1">{children}</div>
    </label>
  );
}

function DecisionColumn({
  title,
  tone,
  items,
  deltaMode
}: {
  title: string;
  tone: "opportunity" | "risk";
  items: MainlineDecisionCard[];
  deltaMode: DeltaMode;
}) {
  const accent =
    tone === "opportunity"
      ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-100"
      : "border-orange-500/30 bg-orange-500/10 text-orange-100";

  return (
    <section className="min-w-0">
      <div className="mb-3 flex items-center justify-between gap-3">
        <h2 className="text-lg font-semibold text-white">{title}</h2>
        <span className={`rounded border px-2 py-1 text-xs ${accent}`}>{items.length} 条</span>
      </div>
      <div className="space-y-3">
        {items.length === 0 ? (
          <div className="rounded border border-slate-800 bg-slate-900/70 p-4 text-sm text-slate-400">
            暂无符合筛选条件的结论。
          </div>
        ) : (
          items.map((item) => <DecisionCard key={`${item.kind}-${item.theme_id}`} item={item} tone={tone} deltaMode={deltaMode} />)
        )}
      </div>
    </section>
  );
}

function DecisionCard({ item, tone, deltaMode }: { item: MainlineDecisionCard; tone: "opportunity" | "risk"; deltaMode: DeltaMode }) {
  const scoreClass = tone === "opportunity" ? "text-emerald-200" : "text-orange-200";
  const borderClass = tone === "opportunity" ? "border-emerald-500/20" : "border-orange-500/20";
  const delta = deltaMode === "7d" ? item.score_delta_7d : item.score_delta_30d;

  return (
    <article className={`rounded border ${borderClass} bg-slate-950/70 p-4`}>
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="truncate text-base font-semibold text-white">{item.name}</h3>
          <p className="mt-1 text-xs text-slate-500">{item.chain_position}</p>
        </div>
        <div className="shrink-0 text-right">
          <p className={`font-display text-2xl font-bold ${scoreClass}`}>{item.score.toFixed(1)}</p>
          <p className="text-xs text-slate-500">评分</p>
        </div>
      </div>
      <div className="mt-3 flex flex-wrap gap-2 text-xs">
        <span className="rounded border border-slate-700 px-2 py-1 text-slate-300">{item.signal_label}</span>
        <span className="rounded border border-slate-700 px-2 py-1 text-slate-300">{item.lifecycle_stage}</span>
        <span className="rounded border border-slate-700 px-2 py-1 text-slate-300">主线 {item.mainline_score.toFixed(1)}</span>
        <span className="rounded border border-slate-700 px-2 py-1 text-slate-300">{deltaMode === "7d" ? "7日" : "30日"} {delta > 0 ? "+" : ""}{delta.toFixed(1)}</span>
        <span className="rounded border border-slate-700 px-2 py-1 text-slate-300">置信度 {confidenceLabels[item.confidence]}</span>
        <span className="rounded border border-slate-700 px-2 py-1 text-slate-300">{item.stock_role_type}</span>
      </div>
      <p className="mt-3 text-sm leading-6 text-slate-200">{item.reason}</p>
      <p className="mt-2 text-sm leading-6 text-cyan-100">{item.action}</p>
      <p className="mt-2 text-xs leading-5 text-slate-500">{item.risk_hint}</p>
      <div className="mt-4 flex items-center justify-between gap-3 text-xs text-slate-500">
        <span>证据 {item.evidence_count} · 更新 {item.updated_at}</span>
        <Link href={item.evidence_href} className="rounded border border-cyan-500/30 px-3 py-1.5 text-cyan-100 transition hover:bg-cyan-500/10">
          查看证据
        </Link>
      </div>
    </article>
  );
}
