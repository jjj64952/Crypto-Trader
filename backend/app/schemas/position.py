from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum


class PositionSide(str, Enum):
    LONG = "long"
    SHORT = "short"


class PositionStatus(str, Enum):
    OPEN = "open"
    CLOSED = "closed"
    LIQUIDATED = "liquidated"


class PositionCreate(BaseModel):
    scenario_id: int
    side: PositionSide
    size_usd: float = Field(..., gt=0)
    leverage: float = Field(default=1.0, ge=1.0, le=50.0)


class PositionResponse(BaseModel):
    id: int
    scenario_id: int
    side: str
    status: str
    entry_price: float
    exit_price: Optional[float]
    size_usd: float
    collateral: float
    leverage: float
    liquidation_price: float
    entry_fee: float
    exit_fee: float
    gas_fee: float
    funding_fee: float
    pnl: float
    pnl_percent: float
    opened_at: datetime
    closed_at: Optional[datetime]

    class Config:
        from_attributes = True



