from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


class PortfolioMetrics(BaseModel):
    scenario_id: int
    scenario_name: str
    initial_capital: float
    current_equity: float
    total_pnl: float
    total_pnl_percent: float
    total_trades: int
    open_positions: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    average_win: float
    average_loss: float
    profit_factor: Optional[float] = None
    max_drawdown: float
    max_drawdown_percent: float
    sharpe_ratio: Optional[float] = None
    sortino_ratio: Optional[float] = None
    total_gas_fees: float
    total_trading_fees: float


class EquityPoint(BaseModel):
    timestamp: datetime
    equity: float
    drawdown: float
    drawdown_percent: float


class PerformanceSummary(BaseModel):
    scenario_id: int
    scenario_name: str
    leverage: float
    equity_curve: List[EquityPoint]
    metrics: PortfolioMetrics


class TradeLogEntry(BaseModel):
    id: int
    scenario_name: str
    side: str
    status: str
    entry_price: float
    exit_price: Optional[float]
    size_usd: float
    leverage: float
    pnl: float
    pnl_percent: float
    fees: float
    opened_at: datetime
    closed_at: Optional[datetime]


class TradeLog(BaseModel):
    trades: List[TradeLogEntry]
    total_count: int
    page: int
    page_size: int



