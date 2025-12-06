"""
Momentum Strategy

Generates signals based on price momentum (rate of change).
- Long when momentum exceeds upper threshold
- Short when momentum falls below lower threshold
"""
from typing import Dict, Any, Optional, List
import numpy as np

from app.strategies.base import BaseStrategy, Signal, StrategySignal


class MomentumStrategy(BaseStrategy):
    """Momentum-based trading strategy."""
    
    def __init__(self, parameters: Dict[str, Any]):
        super().__init__(parameters)
        self.lookback_period = parameters.get("lookback_period", 14)
        self.upper_threshold = parameters.get("upper_threshold", 0.02)  # 2%
        self.lower_threshold = parameters.get("lower_threshold", -0.02)  # -2%
    
    async def evaluate(
        self,
        current_price: float,
        has_open_position: bool,
        position_side: Optional[str] = None,
    ) -> StrategySignal:
        """Evaluate momentum conditions."""
        prices = self.get_prices(self.lookback_period + 1)
        
        if len(prices) < self.lookback_period + 1:
            return StrategySignal(
                signal=Signal.HOLD,
                confidence=0.0,
                reason=f"Insufficient data: need {self.lookback_period + 1} periods",
            )
        
        # Calculate momentum as rate of change
        momentum = (prices[-1] - prices[-self.lookback_period - 1]) / prices[-self.lookback_period - 1]
        
        # Calculate momentum strength (how far past threshold)
        signal = Signal.HOLD
        confidence = 0.0
        reason = ""
        
        if momentum > self.upper_threshold:
            # Strong upward momentum
            strength = (momentum - self.upper_threshold) / self.upper_threshold
            confidence = min(0.9, 0.5 + strength * 0.4)
            
            if has_open_position and position_side == "short":
                signal = Signal.CLOSE_SHORT
                reason = f"Strong upward momentum ({momentum:.2%}), closing short"
            elif not has_open_position:
                signal = Signal.LONG
                reason = f"Strong upward momentum: {momentum:.2%} (threshold: {self.upper_threshold:.2%})"
            else:
                signal = Signal.HOLD
                reason = f"Already long, holding with momentum: {momentum:.2%}"
        
        elif momentum < self.lower_threshold:
            # Strong downward momentum
            strength = (self.lower_threshold - momentum) / abs(self.lower_threshold)
            confidence = min(0.9, 0.5 + strength * 0.4)
            
            if has_open_position and position_side == "long":
                signal = Signal.CLOSE_LONG
                reason = f"Strong downward momentum ({momentum:.2%}), closing long"
            elif not has_open_position:
                signal = Signal.SHORT
                reason = f"Strong downward momentum: {momentum:.2%} (threshold: {self.lower_threshold:.2%})"
            else:
                signal = Signal.HOLD
                reason = f"Already short, holding with momentum: {momentum:.2%}"
        
        else:
            # Neutral momentum
            signal = Signal.HOLD
            confidence = 0.3
            reason = f"Momentum neutral: {momentum:.2%} (thresholds: {self.lower_threshold:.2%} to {self.upper_threshold:.2%})"
            
            # Check for mean reversion exit
            if has_open_position:
                if position_side == "long" and momentum < 0:
                    signal = Signal.CLOSE_LONG
                    confidence = 0.6
                    reason = f"Momentum turning negative ({momentum:.2%}), closing long"
                elif position_side == "short" and momentum > 0:
                    signal = Signal.CLOSE_SHORT
                    confidence = 0.6
                    reason = f"Momentum turning positive ({momentum:.2%}), closing short"
        
        return StrategySignal(
            signal=signal,
            confidence=confidence,
            reason=reason,
            metadata={
                "momentum": momentum * 100,
                "lookback_period": self.lookback_period,
                "price_start": prices[-self.lookback_period - 1],
                "price_end": prices[-1],
            },
        )
    
    def get_required_history_periods(self) -> int:
        return self.lookback_period + 5



