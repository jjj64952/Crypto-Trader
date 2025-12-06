"""
Moving Average Crossover Strategy

Generates signals based on fast/slow moving average crossovers.
- Long when fast MA crosses above slow MA
- Short when fast MA crosses below slow MA
"""
from typing import Dict, Any, Optional, List
import numpy as np

from app.strategies.base import BaseStrategy, Signal, StrategySignal


class MACrossoverStrategy(BaseStrategy):
    """Moving Average Crossover trading strategy."""
    
    def __init__(self, parameters: Dict[str, Any]):
        super().__init__(parameters)
        self.fast_period = parameters.get("fast_period", 10)
        self.slow_period = parameters.get("slow_period", 20)
        self.signal_threshold = parameters.get("signal_threshold", 0.0)
        
        # Track previous MA values for crossover detection
        self._prev_fast_ma: Optional[float] = None
        self._prev_slow_ma: Optional[float] = None
    
    async def evaluate(
        self,
        current_price: float,
        has_open_position: bool,
        position_side: Optional[str] = None,
    ) -> StrategySignal:
        """Evaluate MA crossover conditions."""
        prices = self.get_prices(self.slow_period + 5)
        
        if len(prices) < self.slow_period:
            return StrategySignal(
                signal=Signal.HOLD,
                confidence=0.0,
                reason=f"Insufficient data: need {self.slow_period} periods, have {len(prices)}",
            )
        
        # Calculate moving averages
        fast_ma = np.mean(prices[-self.fast_period:])
        slow_ma = np.mean(prices[-self.slow_period:])
        
        # Calculate MA difference as percentage
        ma_diff = (fast_ma - slow_ma) / slow_ma
        
        signal = Signal.HOLD
        confidence = 0.0
        reason = ""
        
        # Check for crossover
        if self._prev_fast_ma is not None and self._prev_slow_ma is not None:
            prev_diff = (self._prev_fast_ma - self._prev_slow_ma) / self._prev_slow_ma
            
            # Bullish crossover: fast crosses above slow
            if prev_diff <= self.signal_threshold and ma_diff > self.signal_threshold:
                if has_open_position and position_side == "short":
                    signal = Signal.CLOSE_SHORT
                    confidence = min(0.9, abs(ma_diff) * 10)
                    reason = f"Bullish crossover detected, closing short"
                elif not has_open_position:
                    signal = Signal.LONG
                    confidence = min(0.9, abs(ma_diff) * 10)
                    reason = f"Bullish crossover: fast MA ({fast_ma:.4f}) crossed above slow MA ({slow_ma:.4f})"
            
            # Bearish crossover: fast crosses below slow
            elif prev_diff >= -self.signal_threshold and ma_diff < -self.signal_threshold:
                if has_open_position and position_side == "long":
                    signal = Signal.CLOSE_LONG
                    confidence = min(0.9, abs(ma_diff) * 10)
                    reason = f"Bearish crossover detected, closing long"
                elif not has_open_position:
                    signal = Signal.SHORT
                    confidence = min(0.9, abs(ma_diff) * 10)
                    reason = f"Bearish crossover: fast MA ({fast_ma:.4f}) crossed below slow MA ({slow_ma:.4f})"
            
            else:
                signal = Signal.HOLD
                confidence = 0.5
                reason = f"No crossover. MA diff: {ma_diff:.4%}"
        else:
            reason = "Initializing MA values"
        
        # Update previous values
        self._prev_fast_ma = fast_ma
        self._prev_slow_ma = slow_ma
        
        return StrategySignal(
            signal=signal,
            confidence=confidence,
            reason=reason,
            metadata={
                "fast_ma": fast_ma,
                "slow_ma": slow_ma,
                "ma_diff_percent": ma_diff * 100,
            },
        )
    
    def get_required_history_periods(self) -> int:
        return self.slow_period + 5



