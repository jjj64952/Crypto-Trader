from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class ScenarioCreate(BaseModel):
    strategy_id: int
    name: str = Field(..., min_length=1, max_length=100)
    initial_capital: float = Field(default=1000.0, gt=0)
    leverage: float = Field(default=1.0, ge=1.0, le=50.0)


class ScenarioUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    is_running: Optional[bool] = None


class ScenarioResponse(BaseModel):
    id: int
    strategy_id: int
    name: str
    initial_capital: float
    leverage: float
    current_equity: float
    is_running: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ScenarioWithMetrics(ScenarioResponse):
    total_pnl: float = 0.0
    total_pnl_percent: float = 0.0
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    max_drawdown: float = 0.0
    max_drawdown_percent: float = 0.0
    sharpe_ratio: Optional[float] = None
    total_gas_fees: float = 0.0
    total_trading_fees: float = 0.0



