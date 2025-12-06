"""
Breakout Strategy

Generates signals based on price breaking out of a range.
- Long when price breaks above recent high
- Short when price breaks below recent low
"""
from typing import Dict, Any, Optional, List
import numpy as np

from app.strategies.base import BaseStrategy, Signal, StrategySignal


class BreakoutStrategy(BaseStrategy):
    """Breakout trading strategy."""
    
    def __init__(self, parameters: Dict[str, Any]):
        super().__init__(parameters)
        self.lookback_period = parameters.get("lookback_period", 20)
        self.breakout_threshold = parameters.get("breakout_threshold", 0.01)  # 1%
        self._in_breakout = False
        self._breakout_direction: Optional[str] = None
    
    async def evaluate(
        self,
        current_price: float,
        has_open_position: bool,
        position_side: Optional[str] = None,
    ) -> StrategySignal:
        """Evaluate breakout conditions."""
        prices = self.get_prices(self.lookback_period + 1)
        
        if len(prices) < self.lookback_period:
            return StrategySignal(
                signal=Signal.HOLD,
                confidence=0.0,
                reason=f"Insufficient data: need {self.lookback_period} periods",
            )
        
        # Calculate range (excluding current price)
        historical_prices = prices[:-1]
        range_high = max(historical_prices)
        range_low = min(historical_prices)
        range_size = range_high - range_low
        
        # Current price
        price = prices[-1]
        
        # Calculate breakout levels with threshold
        upper_breakout = range_high * (1 + self.breakout_threshold)
        lower_breakout = range_low * (1 - self.breakout_threshold)
        
        signal = Signal.HOLD
        confidence = 0.0
        reason = ""
        
        # Check for breakout above range
        if price > upper_breakout:
            breakout_strength = (price - range_high) / range_high
            confidence = min(0.9, 0.5 + breakout_strength * 5)
            
            if has_open_position and position_side == "short":
                signal = Signal.CLOSE_SHORT
                reason = f"Bullish breakout at {price:.4f}, closing short"
            elif not has_open_position:
                signal = Signal.LONG
                reason = f"Bullish breakout: price {price:.4f} > range high {range_high:.4f} + {self.breakout_threshold:.1%}"
                self._in_breakout = True
                self._breakout_direction = "long"
            else:
                signal = Signal.HOLD
                reason = f"Bullish breakout confirmed, holding long"
        
        # Check for breakout below range
        elif price < lower_breakout:
            breakout_strength = (range_low - price) / range_low
            confidence = min(0.9, 0.5 + breakout_strength * 5)
            
            if has_open_position and position_side == "long":
                signal = Signal.CLOSE_LONG
                reason = f"Bearish breakout at {price:.4f}, closing long"
            elif not has_open_position:
                signal = Signal.SHORT
                reason = f"Bearish breakout: price {price:.4f} < range low {range_low:.4f} - {self.breakout_threshold:.1%}"
                self._in_breakout = True
                self._breakout_direction = "short"
            else:
                signal = Signal.HOLD
                reason = f"Bearish breakout confirmed, holding short"
        
        # Price within range
        else:
            # Check for failed breakout / mean reversion
            if has_open_position:
                mid_range = (range_high + range_low) / 2
                
                if position_side == "long" and price < mid_range:
                    signal = Signal.CLOSE_LONG
                    confidence = 0.6
                    reason = f"Price returned to mid-range ({price:.4f}), closing long"
                elif position_side == "short" and price > mid_range:
                    signal = Signal.CLOSE_SHORT
                    confidence = 0.6
                    reason = f"Price returned to mid-range ({price:.4f}), closing short"
                else:
                    confidence = 0.4
                    reason = f"Price within range [{range_low:.4f}, {range_high:.4f}], holding"
            else:
                confidence = 0.2
                reason = f"Price {price:.4f} within range [{range_low:.4f}, {range_high:.4f}], waiting for breakout"
            
            self._in_breakout = False
            self._breakout_direction = None
        
        return StrategySignal(
            signal=signal,
            confidence=confidence,
            reason=reason,
            suggested_size_percent=min(1.0, confidence),
            metadata={
                "range_high": range_high,
                "range_low": range_low,
                "range_size": range_size,
                "upper_breakout_level": upper_breakout,
                "lower_breakout_level": lower_breakout,
                "current_price": price,
            },
        )
    
    def get_required_history_periods(self) -> int:
        return self.lookback_period + 5



