from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any, Union
from enum import Enum


class StrategyType(str, Enum):
    MA_CROSSOVER = "ma_crossover"
    MOMENTUM = "momentum"
    RSI = "rsi"
    BREAKOUT = "breakout"
    CUSTOM = "custom"


class MAParameters(BaseModel):
    fast_period: int = Field(default=10, ge=2, le=200)
    slow_period: int = Field(default=20, ge=5, le=500)
    signal_threshold: float = Field(default=0.0, ge=0.0)


class MomentumParameters(BaseModel):
    lookback_period: int = Field(default=14, ge=2, le=100)
    upper_threshold: float = Field(default=0.02, ge=0.0)
    lower_threshold: float = Field(default=-0.02, le=0.0)


class RSIParameters(BaseModel):
    period: int = Field(default=14, ge=2, le=100)
    overbought: float = Field(default=70.0, ge=50.0, le=100.0)
    oversold: float = Field(default=30.0, ge=0.0, le=50.0)


class BreakoutParameters(BaseModel):
    lookback_period: int = Field(default=20, ge=5, le=200)
    breakout_threshold: float = Field(default=0.01, ge=0.0)


class StrategyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    strategy_type: StrategyType
    parameters: Union[MAParameters, MomentumParameters, RSIParameters, BreakoutParameters, Dict[str, Any]]


class StrategyUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    strategy_type: Optional[StrategyType] = None
    parameters: Optional[Union[MAParameters, MomentumParameters, RSIParameters, BreakoutParameters, Dict[str, Any]]] = None
    is_active: Optional[bool] = None


class StrategyResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    strategy_type: str
    parameters: Dict[str, Any]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True



