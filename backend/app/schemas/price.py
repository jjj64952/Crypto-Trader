from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


class PriceData(BaseModel):
    symbol: str
    price: float
    timestamp: datetime
    source: str = "gmx"

    class Config:
        from_attributes = True


class PriceCandle(BaseModel):
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: Optional[float] = 0.0

    class Config:
        from_attributes = True


class PriceHistory(BaseModel):
    symbol: str
    candles: List[PriceCandle]
    latest_price: float
    period_high: float
    period_low: float



