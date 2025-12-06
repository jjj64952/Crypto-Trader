"""
RSI Strategy

Generates signals based on Relative Strength Index.
- Long when RSI is oversold (below lower threshold)
- Short when RSI is overbought (above upper threshold)
"""
from typing import Dict, Any, Optional, List
import numpy as np

from app.strategies.base import BaseStrategy, Signal, StrategySignal


class RSIStrategy(BaseStrategy):
    """RSI-based trading strategy."""
    
    def __init__(self, parameters: Dict[str, Any]):
        super().__init__(parameters)
        self.period = parameters.get("period", 14)
        self.overbought = parameters.get("overbought", 70.0)
        self.oversold = parameters.get("oversold", 30.0)
        self._prev_rsi: Optional[float] = None
    
    def _calculate_rsi(self, prices: List[float]) -> Optional[float]:
        """Calculate RSI from price data."""
        if len(prices) < self.period + 1:
            return None
        
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        # Use exponential moving average for smoothing
        avg_gain = np.mean(gains[-self.period:])
        avg_loss = np.mean(losses[-self.period:])
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return float(rsi)
    
    async def evaluate(
        self,
        current_price: float,
        has_open_position: bool,
        position_side: Optional[str] = None,
    ) -> StrategySignal:
        """Evaluate RSI conditions."""
        prices = self.get_prices(self.period + 5)
        
        if len(prices) < self.period + 1:
            return StrategySignal(
                signal=Signal.HOLD,
                confidence=0.0,
                reason=f"Insufficient data: need {self.period + 1} periods",
            )
        
        rsi = self._calculate_rsi(prices)
        
        if rsi is None:
            return StrategySignal(
                signal=Signal.HOLD,
                confidence=0.0,
                reason="Could not calculate RSI",
            )
        
        signal = Signal.HOLD
        confidence = 0.0
        reason = ""
        
        # Overbought conditions
        if rsi >= self.overbought:
            strength = (rsi - self.overbought) / (100 - self.overbought)
            confidence = min(0.9, 0.5 + strength * 0.4)
            
            if has_open_position and position_side == "long":
                signal = Signal.CLOSE_LONG
                reason = f"RSI overbought ({rsi:.1f}), closing long"
            elif not has_open_position:
                signal = Signal.SHORT
                reason = f"RSI overbought at {rsi:.1f} (threshold: {self.overbought})"
            else:
                signal = Signal.HOLD
                reason = f"RSI overbought but already short: {rsi:.1f}"
        
        # Oversold conditions
        elif rsi <= self.oversold:
            strength = (self.oversold - rsi) / self.oversold
            confidence = min(0.9, 0.5 + strength * 0.4)
            
            if has_open_position and position_side == "short":
                signal = Signal.CLOSE_SHORT
                reason = f"RSI oversold ({rsi:.1f}), closing short"
            elif not has_open_position:
                signal = Signal.LONG
                reason = f"RSI oversold at {rsi:.1f} (threshold: {self.oversold})"
            else:
                signal = Signal.HOLD
                reason = f"RSI oversold but already long: {rsi:.1f}"
        
        # Neutral zone - check for divergences or exits
        else:
            # Exit on RSI returning to neutral
            mid_point = (self.overbought + self.oversold) / 2
            
            if has_open_position:
                if position_side == "long" and self._prev_rsi and rsi < self._prev_rsi and rsi > mid_point:
                    signal = Signal.CLOSE_LONG
                    confidence = 0.5
                    reason = f"RSI declining from {self._prev_rsi:.1f} to {rsi:.1f}, taking profit"
                elif position_side == "short" and self._prev_rsi and rsi > self._prev_rsi and rsi < mid_point:
                    signal = Signal.CLOSE_SHORT
                    confidence = 0.5
                    reason = f"RSI rising from {self._prev_rsi:.1f} to {rsi:.1f}, taking profit"
                else:
                    confidence = 0.3
                    reason = f"RSI neutral at {rsi:.1f}, holding position"
            else:
                confidence = 0.2
                reason = f"RSI neutral at {rsi:.1f} (range: {self.oversold} - {self.overbought})"
        
        self._prev_rsi = rsi
        
        return StrategySignal(
            signal=signal,
            confidence=confidence,
            reason=reason,
            metadata={
                "rsi": rsi,
                "overbought": self.overbought,
                "oversold": self.oversold,
            },
        )
    
    def get_required_history_periods(self) -> int:
        return self.period + 5



