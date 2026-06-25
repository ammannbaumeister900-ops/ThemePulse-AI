import http from "node:http";

const today = "2026-06-20";

const payload = {
  market: {
    as_of: today,
    heat_level: "high",
    lifecycle_stage: "spreading",
    summary:
      "AI硬件主线仍处扩散期，部分高位光模块后排股拥挤；资金正在向MLCC、PCB/CCL、液冷材料等上游环节传导。",
    risk_appetite: "medium",
    stance: "balanced"
  },
  data_quality: {
    status: "sample_fallback",
    source_path: null,
    warnings: ["mock API 当前使用样例数据，真实数据尚未接入。"]
  },
  opportunities: [
    {
      theme_id: 101,
      name: "MLCC上游材料",
      kind: "opportunity",
      chain_position: "AI服务器 → 被动元件/MLCC → 陶瓷粉体/电极材料",
      chain_node_ids: ["mlcc", "materials"],
      lifecycle_stage: "扩散早期",
      score: 75.6,
      mainline_score: 65.2,
      score_delta_7d: 18,
      score_delta_30d: 0,
      signal: "worth_tracking",
      signal_label: "值得埋伏",
      reason: "AI服务器带动高端MLCC需求提升，MLCC热度已扩散，但上游材料端尚未充分交易。",
      action: "重点跟踪，等待低位放量或回调企稳。",
      risk_hint: "需验证相关公司业务占比和订单弹性。",
      confidence: "medium",
      evidence_count: 4,
      stock_role_type: "核心受益股",
      updated_at: today,
      evidence_href: "/themes/101"
    },
    {
      theme_id: 102,
      name: "液冷导热材料",
      kind: "opportunity",
      chain_position: "AI服务器 → 液冷散热 → 导热材料",
      chain_node_ids: ["cooling", "materials"],
      lifecycle_stage: "启动期",
      score: 62.3,
      mainline_score: 58.9,
      score_delta_7d: 22,
      score_delta_30d: 0,
      signal: "watch",
      signal_label: "启动迹象",
      reason: "高功率机柜渗透率提升，资金从液冷设备向材料端扩散，当前热度仍未极端。",
      action: "观察放量确认，优先筛选业务纯度高的标的。",
      risk_hint: "若云厂商CAPEX下修，需求弹性会被压缩。",
      confidence: "medium",
      evidence_count: 3,
      stock_role_type: "弹性股",
      updated_at: today,
      evidence_href: "/themes/102"
    }
  ],
  risks: [
    {
      theme_id: 201,
      name: "高位光模块后排股",
      kind: "risk",
      chain_position: "AI服务器 → 光模块/CPO",
      chain_node_ids: ["optical"],
      lifecycle_stage: "高潮期",
      score: 88.3,
      mainline_score: 34.7,
      score_delta_7d: 31,
      score_delta_30d: 0,
      signal: "overheated",
      signal_label: "龙头滞涨",
      reason: "热度处于高位，后排低纯度标的补涨明显，龙头出现放量滞涨。",
      action: "避免追高，已有持仓考虑分批止盈。",
      risk_hint: "若龙头跌破20日线，视为主线退潮信号。",
      confidence: "high",
      evidence_count: 5,
      stock_role_type: "低纯度概念股",
      updated_at: today,
      evidence_href: "/themes/201"
    },
    {
      theme_id: 202,
      name: "低纯度AI应用概念股",
      kind: "risk",
      chain_position: "AI应用 → 情绪映射",
      chain_node_ids: ["application"],
      lifecycle_stage: "扩散后期",
      score: 42.1,
      mainline_score: 31.4,
      score_delta_7d: 20,
      score_delta_30d: 0,
      signal: "reduce",
      signal_label: "基本面证伪风险",
      reason: "媒体讨论度升高，但缺少订单、收入占比和利润弹性证据。",
      action: "降低仓位，等待基本面验证后再评估。",
      risk_hint: "若催化剂兑现后股价不涨，风险评分继续上调。",
      confidence: "medium",
      evidence_count: 2,
      stock_role_type: "伪概念/仅情绪映射",
      updated_at: today,
      evidence_href: "/themes/202"
    }
  ],
  chain_map: [
    { id: "compute", name: "芯片/算力", heat_change: "高位震荡", fund_strength: "强", lifecycle_stage: "主升期", status: "rising", related_theme_ids: [] },
    { id: "server", name: "AI服务器", heat_change: "高", fund_strength: "强", lifecycle_stage: "扩散期", status: "rising", related_theme_ids: [] },
    { id: "optical", name: "光模块/CPO", heat_change: "过热", fund_strength: "拥挤", lifecycle_stage: "高潮期", status: "overheated", related_theme_ids: [201] },
    { id: "pcb", name: "PCB/CCL", heat_change: "升温", fund_strength: "中强", lifecycle_stage: "扩散早期", status: "starting", related_theme_ids: [] },
    { id: "mlcc", name: "被动元件/MLCC", heat_change: "升温", fund_strength: "中", lifecycle_stage: "启动期", status: "starting", related_theme_ids: [101] },
    { id: "cooling", name: "液冷散热", heat_change: "升温", fund_strength: "中强", lifecycle_stage: "启动期", status: "starting", related_theme_ids: [102] },
    { id: "power", name: "电源/连接器", heat_change: "观察", fund_strength: "中", lifecycle_stage: "潜伏期", status: "watch", related_theme_ids: [] },
    { id: "materials", name: "上游材料", heat_change: "升温", fund_strength: "中", lifecycle_stage: "潜伏期", status: "watch", related_theme_ids: [101, 102] },
    { id: "equipment", name: "设备", heat_change: "观察", fund_strength: "弱", lifecycle_stage: "观察期", status: "watch", related_theme_ids: [] },
    { id: "application", name: "AI应用", heat_change: "分化", fund_strength: "弱", lifecycle_stage: "扩散后期", status: "cooling", related_theme_ids: [202] }
  ]
};

function detailFor(card) {
  return {
    theme_id: card.theme_id,
    name: card.name,
    chain_position: card.chain_position,
    kind: card.kind,
    score: card.score,
    mainline_score: card.mainline_score,
    signal: card.signal,
    signal_label: card.signal_label,
    action: card.action,
    risk_hint: card.risk_hint,
    updated_at: card.updated_at,
    lifecycle: {
      stage: card.lifecycle_stage,
      reason: card.reason,
      recent_change: "由样例指标进入规则化判断，真实阶段变化待接入历史数据后确认。",
      confidence: card.confidence
    },
    fundamentals: {
      summary: "基本面样例用于验证证据页结构，真实数据将在阶段5接入。",
      items: [
        { label: "需求强度", score: 72, evidence: "AI服务器需求提供方向级支撑。", source_level: "B" },
        { label: "供给约束", score: 64, evidence: "部分环节扩产周期较长。", source_level: "C" },
        { label: "价格变化", score: 58, evidence: "价格线索仍需公告或产业数据确认。", source_level: "C" },
        { label: "订单/客户验证", score: 52, evidence: "需要逐家公司核验订单和客户结构。", source_level: "C" }
      ]
    },
    capital: {
      summary: "资金强度为样例指标，重点展示资金是否传导而非一日涨跌。",
      items: [
        { label: "资金强度", score: 62, evidence: "样例资金强度处于中等。", source_level: "C" },
        { label: "龙头/中军表现", score: 56, evidence: "等待核心标的进一步确认。", source_level: "C" },
        { label: "成交扩散", score: 66, evidence: "相邻环节存在资金传导。", source_level: "B" }
      ]
    },
    heat: {
      current_score: card.kind === "risk" ? 86 : 38,
      delta_7d: card.score_delta_7d,
      delta_30d: card.score_delta_30d,
      acceleration: card.kind === "risk" ? "热度处于高位，需警惕拥挤。" : "低位升温，尚未进入极端热度。",
      source_structure: [
        { label: "产业证据", score: 68, evidence: "产业侧证据贡献主要热度。", source_level: "B" },
        { label: "媒体讨论", score: 45, evidence: "主流媒体讨论中等。", source_level: "C" },
        { label: "社交热度", score: card.kind === "risk" ? 82 : 25, evidence: "社交热度用于识别拥挤风险。", source_level: "D" }
      ]
    },
    price_position: {
      summary: card.kind === "risk" ? "价格位置偏高，重点观察放量滞涨和趋势破位。" : "价格位置尚未严重透支，等待放量确认。",
      ma20_position: "相对20日均线偏强",
      ma60_position: "处于60日趋势上方",
      ma120_position: "处于中期修复区",
      structure_flags: card.kind === "risk" ? ["高位拥挤", "后排补涨", "观察趋势破位"] : ["未高位放量滞涨", "等待放量确认", "未触发趋势证伪"]
    },
    transmission: {
      upstream: "上游材料/设备",
      downstream_demand: "AI服务器资本开支",
      adjacent_themes: card.chain_node_ids,
      current_layer: card.chain_position,
      next_possible_layers: ["材料", "设备", "高纯度受益股"],
      probability: card.kind === "risk" ? "medium" : "high",
      evidence: "根据产业链节点和样例指标生成，后续接入真实证据。"
    },
    expectation_gap: {
      score: card.kind === "risk" ? 35 : 78,
      summary: card.kind === "risk" ? "热度高于基本面验证，预期差转为风险。" : "基本面较强但热度仍低，存在预期差。",
      drivers: card.kind === "risk" ? ["热度高", "低纯度补涨", "基本面待验证"] : ["基本面强但热度低", "相邻环节已走强", "催化剂待验证"]
    },
    invalidation_rules: [
      { rule_description: "需求低于预期", current_status: "not_triggered", evidence: "当前样例未触发。" },
      { rule_description: "价格或交期转弱", current_status: "not_triggered", evidence: "等待真实数据确认。" },
      { rule_description: "业务纯度不足", current_status: card.kind === "risk" ? "partially_triggered" : "not_triggered", evidence: "需逐家公司验证收入和利润占比。" }
    ],
    catalysts: [
      { event_name: "产业链月度数据", event_type: "行业数据", event_date: "2026-07-05", importance_score: 72, expected_impact: "验证需求持续性。", is_realized: false, market_reaction_after_realized: "未兑现" },
      { event_name: "重点公司中报预告窗口", event_type: "业绩预告", event_date: "2026-07-15", importance_score: 68, expected_impact: "验证订单和利润弹性。", is_realized: false, market_reaction_after_realized: "未兑现" }
    ],
    stock_purity: {
      role_type: card.stock_role_type,
      score: card.kind === "risk" ? 38 : 74,
      summary: "当前是方向级样例，股票纯度需要后续接入公司数据。",
      risks: ["业务占比不足", "订单验证不足", "仅情绪映射风险"]
    }
  };
}

http
  .createServer((request, response) => {
    const path = request.url.split("?")[0];
    const detailMatch = path.match(/^\/api\/mainline-decisions\/(\d+)$/);
    const card = detailMatch ? [...payload.opportunities, ...payload.risks].find((item) => item.theme_id === Number(detailMatch[1])) : null;
    const ok = path === "/health" || path === "/api/mainline-decisions" || Boolean(card);
    const body = path === "/health" ? { status: "ok" } : path === "/api/mainline-decisions" ? payload : card ? detailFor(card) : { detail: "not found" };
    response.writeHead(ok ? 200 : 404, {
      "content-type": "application/json; charset=utf-8",
      "access-control-allow-origin": "*"
    });
    response.end(JSON.stringify(body));
  })
  .listen(8000, "127.0.0.1", () => {
    console.log("V2 mock API listening on http://127.0.0.1:8000");
  });
