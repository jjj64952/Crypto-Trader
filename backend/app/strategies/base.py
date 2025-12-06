"""
Base Strategy Class

Defines the interface that all trading strategies must implement.
"""
from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, Any, Optional, List
from dataclasses import dataclass

from app.services.prices import price_service


class Signal(Enum):
    """Trading signal types."""
    LONG = "long"
    SHORT = "short"
    CLOSE_LONG = "close_long"
    CLOSE_SHORT = "close_short"
    HOLD = "hold"


@dataclass
class StrategySignal:
    """Result of strategy evaluation."""
    signal: Signal
    confidence: float  # 0.0 to 1.0
    reason: str
    suggested_size_percent: float = 1.0  # Percentage of available capital
    stop_loss_percent: Optional[float] = None
    take_profit_percent: Optional[float] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BaseStrategy(ABC):
    """Abstract base class for all trading strategies."""
    
    def __init__(self, parameters: Dict[str, Any]):
        self.parameters = parameters
        self.name = self.__class__.__name__
    
    @abstractmethod
    async def evaluate(self, current_price: float, has_open_position: bool, position_side: Optional[str] = None) -> StrategySignal:
        """
        Evaluate market conditions and return a trading signal.
        
        Args:
            current_price: Current market price
            has_open_position: Whether there's an open position
            position_side: 'long' or 'short' if has_open_position is True
            
        Returns:
            StrategySignal with the recommended action
        """
        pass
    
    @abstractmethod
    def get_required_history_periods(self) -> int:
        """Return the number of price periods needed for this strategy."""
        pass
    
    def get_prices(self, periods: int) -> List[float]:
        """Get recent price data for analysis."""
        return price_service.get_price_for_indicators(periods)
    
    def validate_parameters(self) -> bool:
        """Validate strategy parameters. Override in subclasses."""
        return True



