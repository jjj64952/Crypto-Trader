const API_BASE = '/api';

export interface PriceData {
  symbol: string;
  price: number;
  timestamp: string;
  source: string;
}

export interface PriceCandle {
  symbol: string;
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface PriceHistory {
  symbol: string;
  candles: PriceCandle[];
  latest_price: number;
  period_high: number;
  period_low: number;
}

export interface Strategy {
  id: number;
  name: string;
  description: string | null;
  strategy_type: string;
  parameters: Record<string, any>;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface StrategyCreate {
  name: string;
  description?: string;
  strategy_type: string;
  parameters: Record<string, any>;
}

export interface Scenario {
  id: number;
  strategy_id: number;
  name: string;
  initial_capital: number;
  leverage: number;
  current_equity: number;
  is_running: boolean;
  created_at: string;
  updated_at: string;
}

export interface ScenarioWithMetrics extends Scenario {
  total_pnl: number;
  total_pnl_percent: number;
  total_trades: number;
  winning_trades: number;
  losing_trades: number;
  win_rate: number;
  max_drawdown: number;
  max_drawdown_percent: number;
  sharpe_ratio: number | null;
  total_gas_fees: number;
  total_trading_fees: number;
}

export interface ScenarioCreate {
  strategy_id: number;
  name: string;
  initial_capital: number;
  leverage: number;
}

export interface PortfolioMetrics {
  scenario_id: number;
  scenario_name: string;
  initial_capital: number;
  current_equity: number;
  total_pnl: number;
  total_pnl_percent: number;
  total_trades: number;
  open_positions: number;
  winning_trades: number;
  losing_trades: number;
  win_rate: number;
  average_win: number;
  average_loss: number;
  profit_factor: number | null;
  max_drawdown: number;
  max_drawdown_percent: number;
  sharpe_ratio: number | null;
  sortino_ratio: number | null;
  total_gas_fees: number;
  total_trading_fees: number;
}

export interface EquityPoint {
  timestamp: string;
  equity: number;
  drawdown: number;
  drawdown_percent: number;
}

export interface PerformanceSummary {
  scenario_id: number;
  scenario_name: string;
  leverage: number;
  equity_curve: EquityPoint[];
  metrics: PortfolioMetrics;
}

export interface TradeLogEntry {
  id: number;
  scenario_name: string;
  side: string;
  status: string;
  entry_price: number;
  exit_price: number | null;
  size_usd: number;
  leverage: number;
  pnl: number;
  pnl_percent: number;
  fees: number;
  opened_at: string;
  closed_at: string | null;
}

export interface TradeLog {
  trades: TradeLogEntry[];
  total_count: number;
  page: number;
  page_size: number;
}

// API Functions
async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });
  
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }
  
  return response.json();
}

// Prices
export const pricesApi = {
  getCurrent: () => fetchJson<PriceData>(`${API_BASE}/prices/current`),
  getHistory: (hours = 24) => fetchJson<PriceHistory>(`${API_BASE}/prices/history?hours=${hours}`),
  getCandles: (limit = 100) => fetchJson<PriceCandle[]>(`${API_BASE}/prices/candles?limit=${limit}`),
};

// Strategies
export const strategiesApi = {
  list: (activeOnly = false) => 
    fetchJson<Strategy[]>(`${API_BASE}/strategies?active_only=${activeOnly}`),
  get: (id: number) => fetchJson<Strategy>(`${API_BASE}/strategies/${id}`),
  create: (data: StrategyCreate) => 
    fetchJson<Strategy>(`${API_BASE}/strategies`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  update: (id: number, data: Partial<StrategyCreate>) =>
    fetchJson<Strategy>(`${API_BASE}/strategies/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    }),
  delete: (id: number) =>
    fetch(`${API_BASE}/strategies/${id}`, { method: 'DELETE' }),
};

// Scenarios
export const scenariosApi = {
  list: (strategyId?: number) => {
    const params = strategyId ? `?strategy_id=${strategyId}` : '';
    return fetchJson<Scenario[]>(`${API_BASE}/scenarios${params}`);
  },
  get: (id: number) => fetchJson<ScenarioWithMetrics>(`${API_BASE}/scenarios/${id}`),
  create: (data: ScenarioCreate) =>
    fetchJson<Scenario>(`${API_BASE}/scenarios`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  start: (id: number) =>
    fetchJson<Scenario>(`${API_BASE}/scenarios/${id}/start`, { method: 'POST' }),
  stop: (id: number) =>
    fetchJson<Scenario>(`${API_BASE}/scenarios/${id}/stop`, { method: 'POST' }),
  cloneWithLeverage: (strategyId: number, namePrefix: string, leverageValues: number[]) =>
    fetchJson<Scenario[]>(`${API_BASE}/scenarios/clone-with-leverage`, {
      method: 'POST',
      body: JSON.stringify({
        strategy_id: strategyId,
        name_prefix: namePrefix,
        leverage_values: leverageValues,
      }),
    }),
  delete: (id: number) =>
    fetch(`${API_BASE}/scenarios/${id}`, { method: 'DELETE' }),
};

// Portfolio
export const portfolioApi = {
  getMetrics: (scenarioId: number) =>
    fetchJson<PortfolioMetrics>(`${API_BASE}/portfolio/metrics/${scenarioId}`),
  getPerformance: (scenarioId: number) =>
    fetchJson<PerformanceSummary>(`${API_BASE}/portfolio/performance/${scenarioId}`),
  compare: (scenarioIds: number[]) =>
    fetchJson<PerformanceSummary[]>(`${API_BASE}/portfolio/compare?scenario_ids=${scenarioIds.join(',')}`),
  getTrades: (scenarioId?: number, page = 1, pageSize = 50) => {
    const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) });
    if (scenarioId) params.set('scenario_id', String(scenarioId));
    return fetchJson<TradeLog>(`${API_BASE}/portfolio/trades?${params}`);
  },
};



