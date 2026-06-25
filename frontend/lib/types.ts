export type ThemeRankingItem = {
  id: number;
  name: string;
  code: string | null;
  theme_type: string;
  source: string;
  heat_score: number | null;
  stage: string | null;
  catalyst_summary: string | null;
  fund_score: number | null;
  momentum_score: number | null;
  diffusion_score: number | null;
  persistence_score: number | null;
  policy_score: number | null;
  crowding_score: number | null;
  latest_score: number | null;
  latest_status: string | null;
  week_start: string | null;
  week_end: string | null;
  stock_count: number;
  core_bottleneck: string | null;
  max_benefit_direction: string | null;
};

export type ThemeScorePoint = {
  week_start: string;
  week_end: string;
  overall_score: number;
  average_return: number;
  median_return: number;
  advancing_ratio: number;
  turnover_ratio: number;
  strong_weeks: number;
  status: string;
};

export type ThemeStockItem = {
  id: number;
  symbol: string;
  name: string;
  latest_close_price: number | null;
  latest_pct_change: number | null;
  latest_turnover_amount: number | null;
};

export type ThemeDetail = {
  id: number;
  name: string;
  code: string | null;
  theme_type: string;
  source: string;
  heat_score: number | null;
  stage: string | null;
  catalyst_summary: string | null;
  fund_score: number | null;
  momentum_score: number | null;
  diffusion_score: number | null;
  persistence_score: number | null;
  policy_score: number | null;
  crowding_score: number | null;
  latest_score: number | null;
  latest_status: string | null;
  stock_count: number;
  score_history: ThemeScorePoint[];
  stocks: ThemeStockItem[];
  thesis: string | null;
  validation_questions: string[];
  risks: string[];
};

export type ThemeChainSegment = {
  id: number;
  theme_id: number;
  segment_name: string;
  segment_type: "upstream" | "midstream" | "downstream" | "application" | string;
  role_description: string | null;
  demand_driver: string | null;
  demand_score: number;
  supply_constraint_score: number;
  expansion_difficulty_score: number;
  tech_barrier_score: number;
  price_power_score: number;
  listed_company_summary: string | null;
  created_at: string;
  updated_at: string;
};

export type ThemeBottleneck = {
  id: number;
  theme_id: number;
  segment_id: number;
  segment_name: string;
  bottleneck_score: number;
  bottleneck_reason: string;
  confidence_level: string;
  evidence_summary: string | null;
  risk_summary: string | null;
  created_at: string;
  updated_at: string;
};

export type ThemeCompany = {
  id: number;
  theme_id: number;
  segment_id: number;
  segment_name: string;
  stock_code: string;
  stock_name: string;
  benefit_level: "core" | "secondary" | "concept" | "fake" | string;
  purity_score: number;
  earnings_elasticity_score: number;
  order_validation_score: number;
  capacity_advantage_score: number;
  valuation_score: number;
  crowding_reverse_score: number;
  total_benefit_score: number;
  benefit_logic: string | null;
  evidence_summary: string | null;
  risk_summary: string | null;
  created_at: string;
  updated_at: string;
};

export type ResearchEvidence = {
  id: number;
  theme_id: number;
  segment_id: number | null;
  company_id: number | null;
  evidence_type: "news" | "report" | "announcement" | "data" | "manual" | string;
  title: string;
  source: string | null;
  url: string | null;
  summary: string | null;
  reliability_score: number;
  created_at: string;
};

export type ThemeScoreDetail = {
  policy_score: number;
  industry_trend_score: number;
  capital_attention_score: number;
  breadth_score: number;
  persistence_score: number;
  bottleneck_score: number;
  earnings_visibility_score: number;
  crowding_risk_score: number;
  catalyst_score: number;
  evidence: Array<{
    title: string;
    source: string | null;
    summary: string;
    reliability_score: number;
  }>;
  risks: string[];
};

export type ThemeAnalyzeResponse = {
  theme_id: number;
  theme_name: string;
  theme_score: number;
  theme_level: "弱主题" | "观察主题" | "强主题候选" | "主线级别" | string;
  confidence: "低" | "中" | "高" | string;
  score_detail: ThemeScoreDetail;
  chain: ThemeChainSegment[];
  bottlenecks: ThemeBottleneck[];
  companies: ThemeCompany[];
  evidence: ResearchEvidence[];
  risks: string[];
  report_id: number;
};

export type MispricedStockResponse = {
  theme_id: number;
  stock_id: number;
  stock_code: string;
  stock_name: string;
  mispricing_score: number;
  mispricing_type: string;
  conclusion: "值得深入研究" | "观察" | "暂不成立" | string;
  valuation_gap: number;
  market_awareness_gap: number;
  earnings_upside: number;
  risk_score: number;
  catalyst_score: number;
  evidence: Array<{
    title: string;
    summary: string;
    source: string;
  }>;
  risks: string[];
  required_follow_up_data: string[];
  report_id: number;
};

export type ResearchReport = {
  id: number;
  theme_id: number;
  stock_id: number | null;
  report_type: "theme" | "stock" | string;
  title: string;
  markdown: string;
  created_at: string;
};

export type ThemeStockRole =
  | "龙头"
  | "中军"
  | "弹性标的"
  | "补涨"
  | "风险后排";

export type ThemeStockStructureItem = {
  stockCode: string;
  stockName: string;
  themeId: string;
  marketCap: number;
  turnoverAmount: number;
  turnoverRankInTheme: number;
  return5d: number;
  return10d: number;
  return20d: number;
  maxDrawdown5d: number;
  volumeRatio: number;
  newHigh20d: boolean;
  limitUpCount10d: number;
  themeRelevance: number;
  stockScore: number;
  role: ThemeStockRole;
  reasons: string[];
  risks: string[];
};

export type StockStructureThemeOption = {
  id: number;
  name: string;
  latestScore: number | null;
  stockCount: number;
};

export type StockStructureResponse = {
  generatedAt: string;
  latestTradeDate: string | null;
  isTodayData: boolean;
  theme: {
    id: number;
    name: string;
    code: string | null;
    themeType: string;
    latestScore: number | null;
    stockCount: number;
  };
  themes: StockStructureThemeOption[];
  stocks: ThemeStockStructureItem[];
};

export type DashboardMetric = {
  label: string;
  value: number | string;
  unit: string | null;
  delta: number | null;
  tone: "up" | "down" | "hot" | "neutral" | string;
};

export type DashboardHeatmapItem = {
  id: number;
  name: string;
  value: number;
  change: number;
  stock_count: number;
};

export type DashboardRankingItem = {
  id: number;
  rank: number;
  name: string;
  heat: number;
  change: number;
  trend: number[];
};

export type DashboardDistributionItem = {
  label: string;
  value: number;
  tone: "up" | "down" | string;
};

export type DashboardFlowItem = {
  label: string;
  value: number;
  tone: "up" | "down" | "neutral" | string;
};

export type DashboardHotspotItem = {
  rank: number;
  title: string;
  heat: number;
  duration: string;
  tone: "up" | "down" | string;
};

export type DashboardTickerItem = {
  time: string;
  text: string;
};

export type DashboardNewsItem = {
  title: string;
  summary: string | null;
  published_at: string | null;
  source: string;
  url: string | null;
};

export type DashboardJobSummary = {
  id: number | null;
  status: string;
  stage: string;
  message: string | null;
  error_message: string | null;
  processed_count: number;
  total_count: number;
  score_count: number;
  started_at: string | null;
  heartbeat_at: string | null;
  finished_at: string | null;
};

export type DashboardDataQuality = {
  status: "healthy" | "partial" | "warning" | string;
  quote_coverage_ratio: number;
  stock_count: number;
  quote_count: number;
  warnings: string[];
};

export type DashboardOverview = {
  generated_at: string;
  latest_trade_date: string | null;
  job: DashboardJobSummary;
  data_quality: DashboardDataQuality;
  metrics: DashboardMetric[];
  heatmap: DashboardHeatmapItem[];
  ranking: DashboardRankingItem[];
  distribution: DashboardDistributionItem[];
  flows: DashboardFlowItem[];
  hotspots: DashboardHotspotItem[];
  news: DashboardNewsItem[];
  ticker: DashboardTickerItem[];
};

export type ComputeJobStatus = {
  id: number;
  status: string;
  stage: string;
  current_theme_type: string | null;
  current_theme_index: number;
  total_theme_count: number;
  processed_theme_count: number;
  synced_theme_count: number;
  score_count: number;
  last_theme_name: string | null;
  message: string | null;
  error_message: string | null;
  created_at: string;
  started_at: string | null;
  heartbeat_at: string | null;
  finished_at: string | null;
};

export type ComputeJobTriggerResponse = {
  success: boolean;
  message: string;
  job: ComputeJobStatus;
};

export type MainlineSectorMetrics = {
  fund: number;
  return_strength: number;
  breadth: number;
  persistence: number;
  catalyst: number;
  catalyst_trend: "up" | "down" | "flat";
  crowding_penalty: number;
};

export type MainlineNewsItem = {
  time: string | null;
  media: string;
  sentiment: "positive" | "negative" | "neutral";
  title: string;
};

export type MainlineCoreStock = {
  code: string;
  name: string;
  reason: string;
};

export type MainlineSector = {
  theme_id: number;
  sector_name: string;
  sector_code: string | null;
  super_type: "科技" | "资源";
  overall_score: number;
  total_score: number;
  status: "强主线" | "潜在主线" | "轮动热点" | "弱热点" | "噪音";
  phase: "萌芽" | "确认" | "主升" | "高潮" | "退潮";
  metrics: MainlineSectorMetrics;
  recent_major_news: MainlineNewsItem[];
  core_stocks: {
    leaders: MainlineCoreStock[];
    heavyweights: MainlineCoreStock[];
  };
};

export type MainlineRadarResponse = {
  date: string;
  market_summary: {
    status: "主线清晰" | "多线轮动" | "弱势混沌" | "退潮观察";
    active_mainlines_count: number;
  };
  sectors: MainlineSector[];
};

export type MainlineDecisionCard = {
  theme_id: number;
  name: string;
  kind: "opportunity" | "risk";
  chain_position: string;
  chain_node_ids: string[];
  lifecycle_stage: string;
  score: number;
  mainline_score: number;
  score_delta_7d: number;
  score_delta_30d: number;
  signal: "watch" | "worth_tracking" | "pullback_watch" | "overheated" | "reduce" | "data_insufficient";
  signal_label: string;
  reason: string;
  action: string;
  risk_hint: string;
  confidence: "low" | "medium" | "high";
  evidence_count: number;
  stock_role_type: string;
  updated_at: string;
  evidence_href: string;
};

export type MainlineChainNode = {
  id: string;
  name: string;
  heat_change: string;
  fund_strength: string;
  lifecycle_stage: string;
  status: "watch" | "starting" | "rising" | "overheated" | "cooling";
  related_theme_ids: number[];
};

export type MainlineDecisionResponse = {
  market: {
    as_of: string;
    heat_level: "low" | "medium" | "high" | "overheated";
    lifecycle_stage: "dormant" | "starting" | "rising" | "spreading" | "climax" | "cooling" | "second_wave";
    summary: string;
    risk_appetite: "strong" | "medium" | "weak";
    stance: "active" | "balanced" | "cautious" | "defensive";
  };
  data_quality: {
    status: "file" | "sample_fallback";
    source_path: string | null;
    warnings: string[];
  };
  opportunities: MainlineDecisionCard[];
  risks: MainlineDecisionCard[];
  chain_map: MainlineChainNode[];
};

export type EvidenceScoreItem = {
  label: string;
  score: number;
  evidence: string;
  source_level: "S" | "A" | "B" | "C" | "D" | "E";
};

export type MainlineDecisionDetailResponse = {
  theme_id: number;
  name: string;
  chain_position: string;
  kind: "opportunity" | "risk";
  score: number;
  mainline_score: number;
  signal: MainlineDecisionCard["signal"];
  signal_label: string;
  action: string;
  risk_hint: string;
  updated_at: string;
  lifecycle: {
    stage: string;
    reason: string;
    recent_change: string;
    confidence: "low" | "medium" | "high";
  };
  fundamentals: {
    summary: string;
    items: EvidenceScoreItem[];
  };
  capital: {
    summary: string;
    items: EvidenceScoreItem[];
  };
  heat: {
    current_score: number;
    delta_7d: number;
    delta_30d: number;
    acceleration: string;
    source_structure: EvidenceScoreItem[];
  };
  price_position: {
    summary: string;
    ma20_position: string;
    ma60_position: string;
    ma120_position: string;
    structure_flags: string[];
  };
  transmission: {
    upstream: string;
    downstream_demand: string;
    adjacent_themes: string[];
    current_layer: string;
    next_possible_layers: string[];
    probability: "low" | "medium" | "high";
    evidence: string;
  };
  expectation_gap: {
    score: number;
    summary: string;
    drivers: string[];
  };
  invalidation_rules: Array<{
    rule_description: string;
    current_status: "not_triggered" | "partially_triggered" | "triggered";
    evidence: string;
  }>;
  catalysts: Array<{
    event_name: string;
    event_type: string;
    event_date: string;
    importance_score: number;
    expected_impact: string;
    is_realized: boolean;
    market_reaction_after_realized: string;
  }>;
  stock_purity: {
    role_type: string;
    score: number;
    summary: string;
    risks: string[];
  };
  stocks: Array<{
    code: string;
    name: string;
    pct_change: number;
    turnover_amount: number;
    purity_score: number;
    role_type: string;
    reason: string;
    risks: string[];
  }>;
};

