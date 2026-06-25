import Link from "next/link";
import { notFound } from "next/navigation";

import { getMainlineDecisionDetail } from "@/lib/api";
import { EvidenceScoreItem, MainlineDecisionDetailResponse } from "@/lib/types";

export const dynamic = "force-dynamic";

const confidenceLabels: Record<MainlineDecisionDetailResponse["lifecycle"]["confidence"], string> = {
  low: "低",
  medium: "中",
  high: "高"
};

const probabilityLabels: Record<MainlineDecisionDetailResponse["transmission"]["probability"], string> = {
  low: "低",
  medium: "中",
  high: "高"
};

const invalidationLabels: Record<MainlineDecisionDetailResponse["invalidation_rules"][number]["current_status"], string> = {
  not_triggered: "未触发",
  partially_triggered: "部分触发",
  triggered: "已触发"
};

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="rounded border border-slate-800 bg-slate-950/70 p-4">
      <h2 className="text-base font-semibold text-white">{title}</h2>
      <div className="mt-3">{children}</div>
    </section>
  );
}

function ScoreItems({ items }: { items: EvidenceScoreItem[] }) {
  return (
    <div className="space-y-2">
      {items.map((item) => (
        <div key={`${item.label}-${item.source_level}`} className="rounded border border-slate-800 bg-slate-900/60 p-3">
          <div className="flex items-center justify-between gap-3">
            <p className="font-medium text-slate-100">{item.label}</p>
            <p className="text-sm text-cyan-100">{item.score.toFixed(1)} / {item.source_level}级</p>
          </div>
          <p className="mt-2 text-sm leading-6 text-slate-400">{item.evidence}</p>
        </div>
      ))}
    </div>
  );
}

export default async function ThemeDetailPage({ params }: { params: { id: string } }) {
  const themeId = Number(params.id);
  if (!Number.isInteger(themeId)) {
    notFound();
  }

  let detail: MainlineDecisionDetailResponse;
  try {
    detail = await getMainlineDecisionDetail(themeId);
  } catch {
    notFound();
  }

  const tone = detail.kind === "opportunity" ? "text-emerald-200" : "text-orange-200";

  return (
    <main className="min-h-screen bg-[#07111f] p-4 text-slate-100">
      <header className="mb-4 border-b border-slate-800 pb-4">
        <Link href="/" className="text-sm text-cyan-200 transition hover:text-cyan-100">
          返回看板
        </Link>
        <div className="mt-3 flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="text-xs uppercase text-cyan-300/80">Evidence Detail</p>
            <h1 className="mt-1 text-2xl font-bold text-white">{detail.name}</h1>
            <p className="mt-2 max-w-4xl text-sm leading-6 text-slate-400">{detail.chain_position}</p>
          </div>
          <div className="text-right">
            <p className={`font-display text-3xl font-bold ${tone}`}>{detail.score.toFixed(1)}</p>
            <p className="text-xs text-slate-500">更新 {detail.updated_at}</p>
          </div>
        </div>
      </header>

      <section className="mb-4 grid gap-3 md:grid-cols-3">
        <div className="rounded border border-slate-800 bg-slate-950/70 p-4">
          <p className="text-xs text-slate-500">生命周期</p>
          <p className="mt-1 font-semibold text-white">{detail.lifecycle.stage}</p>
          <p className="mt-1 text-xs text-cyan-100">{detail.signal_label} · 主线强度 {detail.mainline_score.toFixed(1)}</p>
          <p className="mt-2 text-sm leading-6 text-slate-400">{detail.lifecycle.reason}</p>
        </div>
        <div className="rounded border border-slate-800 bg-slate-950/70 p-4">
          <p className="text-xs text-slate-500">操作建议</p>
          <p className="mt-1 text-sm leading-6 text-cyan-100">{detail.action}</p>
          <p className="mt-2 text-xs text-slate-500">置信度 {confidenceLabels[detail.lifecycle.confidence]}</p>
        </div>
        <div className="rounded border border-slate-800 bg-slate-950/70 p-4">
          <p className="text-xs text-slate-500">风险提示</p>
          <p className="mt-1 text-sm leading-6 text-orange-100">{detail.risk_hint}</p>
        </div>
      </section>

      <div className="grid gap-4 lg:grid-cols-2">
        <Section title="基本面强度">
          <p className="mb-3 text-sm leading-6 text-slate-400">{detail.fundamentals.summary}</p>
          <ScoreItems items={detail.fundamentals.items} />
        </Section>

        <Section title="资金强度">
          <p className="mb-3 text-sm leading-6 text-slate-400">{detail.capital.summary}</p>
          <ScoreItems items={detail.capital.items} />
        </Section>

        <Section title="热度趋势">
          <div className="mb-3 grid gap-2 text-sm sm:grid-cols-3">
            <p className="rounded border border-slate-800 p-2">当前 {detail.heat.current_score.toFixed(1)}</p>
            <p className="rounded border border-slate-800 p-2">7日 {detail.heat.delta_7d.toFixed(1)}</p>
            <p className="rounded border border-slate-800 p-2">30日 {detail.heat.delta_30d.toFixed(1)}</p>
          </div>
          <p className="mb-3 text-sm leading-6 text-slate-400">{detail.heat.acceleration}</p>
          <ScoreItems items={detail.heat.source_structure} />
        </Section>

        <Section title="股价位置与筹码结构">
          <p className="text-sm leading-6 text-slate-400">{detail.price_position.summary}</p>
          <div className="mt-3 grid gap-2 text-sm sm:grid-cols-3">
            <p className="rounded border border-slate-800 p-2">{detail.price_position.ma20_position}</p>
            <p className="rounded border border-slate-800 p-2">{detail.price_position.ma60_position}</p>
            <p className="rounded border border-slate-800 p-2">{detail.price_position.ma120_position}</p>
          </div>
          <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-300">
            {detail.price_position.structure_flags.map((flag) => (
              <span key={flag} className="rounded border border-slate-700 px-2 py-1">{flag}</span>
            ))}
          </div>
        </Section>

        <Section title="产业链传导">
          <div className="space-y-2 text-sm leading-6 text-slate-400">
            <p>上游：{detail.transmission.upstream}</p>
            <p>下游需求：{detail.transmission.downstream_demand}</p>
            <p>当前层级：{detail.transmission.current_layer}</p>
            <p>传导概率：{probabilityLabels[detail.transmission.probability]}</p>
            <p>{detail.transmission.evidence}</p>
          </div>
          <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-300">
            {detail.transmission.next_possible_layers.map((layer) => (
              <span key={layer} className="rounded border border-cyan-500/30 px-2 py-1 text-cyan-100">{layer}</span>
            ))}
          </div>
        </Section>

        <Section title="预期差识别">
          <p className="text-2xl font-bold text-emerald-200">{detail.expectation_gap.score.toFixed(1)}</p>
          <p className="mt-2 text-sm leading-6 text-slate-400">{detail.expectation_gap.summary}</p>
          <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-300">
            {detail.expectation_gap.drivers.map((driver) => (
              <span key={driver} className="rounded border border-slate-700 px-2 py-1">{driver}</span>
            ))}
          </div>
        </Section>

        <Section title="反证条件">
          <div className="space-y-2">
            {detail.invalidation_rules.map((rule) => (
              <div key={rule.rule_description} className="rounded border border-slate-800 bg-slate-900/60 p-3">
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium text-slate-100">{rule.rule_description}</p>
                  <p className="text-xs text-orange-100">{invalidationLabels[rule.current_status]}</p>
                </div>
                <p className="mt-2 text-sm leading-6 text-slate-400">{rule.evidence}</p>
              </div>
            ))}
          </div>
        </Section>

        <Section title="催化剂日历">
          <div className="space-y-2">
            {detail.catalysts.map((event) => (
              <div key={event.event_name} className="rounded border border-slate-800 bg-slate-900/60 p-3">
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium text-slate-100">{event.event_name}</p>
                  <p className="text-xs text-slate-500">{event.event_date}</p>
                </div>
                <p className="mt-2 text-sm leading-6 text-slate-400">{event.expected_impact}</p>
                <p className="mt-1 text-xs text-slate-500">重要性 {event.importance_score.toFixed(1)} · {event.market_reaction_after_realized}</p>
              </div>
            ))}
          </div>
        </Section>

        <Section title="个股主线纯度">
          <p className="text-xl font-semibold text-white">{detail.stock_purity.role_type} · {detail.stock_purity.score.toFixed(1)}</p>
          <p className="mt-2 text-sm leading-6 text-slate-400">{detail.stock_purity.summary}</p>
          <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-300">
            {detail.stock_purity.risks.map((risk) => (
              <span key={risk} className="rounded border border-orange-500/30 px-2 py-1 text-orange-100">{risk}</span>
            ))}
          </div>
          {detail.stocks.length > 0 ? (
            <div className="mt-4 space-y-2">
              {detail.stocks.map((stock) => (
                <div key={stock.code} className="rounded border border-slate-800 bg-slate-900/60 p-3">
                  <div className="flex items-center justify-between gap-3">
                    <div>
                      <p className="font-medium text-slate-100">
                        {stock.name} <span className="text-xs text-slate-500">{stock.code}</span>
                      </p>
                      <p className="mt-1 text-xs text-cyan-100">{stock.role_type} 路 绾害 {stock.purity_score.toFixed(1)}</p>
                    </div>
                    <div className="text-right text-xs">
                      <p className={stock.pct_change >= 0 ? "text-emerald-200" : "text-orange-200"}>{stock.pct_change.toFixed(2)}%</p>
                      <p className="mt-1 text-slate-500">{(stock.turnover_amount / 100000000).toFixed(1)}浜?</p>
                    </div>
                  </div>
                  <p className="mt-2 text-xs leading-5 text-slate-400">{stock.reason}</p>
                </div>
              ))}
            </div>
          ) : null}
        </Section>
      </div>
    </main>
  );
}
