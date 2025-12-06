"""
Price Service for managing XRP/USD price data.

Handles polling, caching, and providing price data to the application.
"""
import asyncio
from collections import deque
from datetime import datetime, timedelta
from typing import List, Optional, Deque
import numpy as np

from app.config import get_settings
from app.clients.gmx import gmx_client
from app.schemas.price import PriceData, PriceCandle, PriceHistory

settings = get_settings()


class PriceService:
    """Service for managing price data with caching and history."""
    
    def __init__(self):
        self._current_price: Optional[PriceData] = None
        self._price_history: Deque[PriceData] = deque(maxlen=settings.candle_cache_size * 12)  # Store tick data
        self._candle_cache: Deque[PriceCandle] = deque(maxlen=settings.candle_cache_size)
        self._is_polling = False
        self._last_candle_time: Optional[datetime] = None
        self._candle_data: List[float] = []  # Prices within current candle period
    
    async def get_current_price(self) -> PriceData:
        """Get the current XRP/USD price."""
        if self._current_price is None:
            await self._fetch_price()
        return self._current_price
    
    async def get_price_history(
        self,
        hours: int = 24,
        interval_minutes: int = 5,
    ) -> PriceHistory:
        """Get price history for the specified time period."""
        candles = list(self._candle_cache)
        
        if not candles:
            # If no candles, return current price as single point
            current = await self.get_current_price()
            return PriceHistory(
                symbol="XRP/USD",
                candles=[],
                latest_price=current.price,
                period_high=current.price,
                period_low=current.price,
            )
        
        # Filter candles by time period
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        filtered_candles = [c for c in candles if c.timestamp >= cutoff]
        
        if not filtered_candles:
            filtered_candles = candles[-10:]  # Return at least last 10 candles
        
        latest_price = filtered_candles[-1].close if filtered_candles else self._current_price.price
        period_high = max(c.high for c in filtered_candles) if filtered_candles else latest_price
        period_low = min(c.low for c in filtered_candles) if filtered_candles else latest_price
        
        return PriceHistory(
            symbol="XRP/USD",
            candles=filtered_candles,
            latest_price=latest_price,
            period_high=period_high,
            period_low=period_low,
        )
    
    async def get_candles(
        self,
        start_time: datetime,
        end_time: datetime,
        limit: int = 100,
    ) -> List[PriceCandle]:
        """Get candles within the specified time range."""
        candles = [
            c for c in self._candle_cache
            if start_time <= c.timestamp <= end_time
        ]
        return candles[-limit:]
    
    async def _fetch_price(self):
        """Fetch current price from GMX."""
        try:
            price_data = await gmx_client.get_xrp_price()
            self._current_price = PriceData(
                symbol=price_data["symbol"],
                price=price_data["mark_price"],
                timestamp=price_data["timestamp"],
                source=price_data["source"],
            )
            self._price_history.append(self._current_price)
            self._candle_data.append(price_data["mark_price"])
            
            # Build candles every 5 minutes
            await self._update_candles()
            
        except Exception as e:
            print(f"Error fetching price: {e}")
            if self._current_price is None:
                # Initialize with a placeholder if first fetch fails
                self._current_price = PriceData(
                    symbol="XRP/USD",
                    price=0.0,
                    timestamp=datetime.utcnow(),
                    source="error",
                )
    
    async def _update_candles(self):
        """Aggregate tick data into candles."""
        now = datetime.utcnow()
        candle_interval = timedelta(minutes=5)
        
        # Round down to nearest candle interval
        current_candle_time = now.replace(
            minute=(now.minute // 5) * 5,
            second=0,
            microsecond=0
        )
        
        if self._last_candle_time is None:
            self._last_candle_time = current_candle_time
            return
        
        if current_candle_time > self._last_candle_time and self._candle_data:
            # Create a new candle from accumulated data
            candle = PriceCandle(
                symbol="XRP/USD",
                timestamp=self._last_candle_time,
                open=self._candle_data[0],
                high=max(self._candle_data),
                low=min(self._candle_data),
                close=self._candle_data[-1],
                volume=0.0,  # We don't have volume data
            )
            self._candle_cache.append(candle)
            self._candle_data = [self._candle_data[-1]]  # Start new candle with last price
            self._last_candle_time = current_candle_time
    
    async def start_polling(self):
        """Start the price polling loop."""
        self._is_polling = True
        while self._is_polling:
            await self._fetch_price()
            await asyncio.sleep(settings.price_poll_interval_seconds)
    
    def stop_polling(self):
        """Stop the price polling loop."""
        self._is_polling = False
    
    def get_price_for_indicators(self, periods: int = 50) -> List[float]:
        """Get recent prices for indicator calculation."""
        if len(self._candle_cache) >= periods:
            return [c.close for c in list(self._candle_cache)[-periods:]]
        elif self._price_history:
            return [p.price for p in list(self._price_history)[-periods:]]
        return []
    
    def calculate_sma(self, periods: int) -> Optional[float]:
        """Calculate Simple Moving Average."""
        prices = self.get_price_for_indicators(periods)
        if len(prices) >= periods:
            return np.mean(prices[-periods:])
        return None
    
    def calculate_ema(self, periods: int) -> Optional[float]:
        """Calculate Exponential Moving Average."""
        prices = self.get_price_for_indicators(periods)
        if len(prices) >= periods:
            return float(np.mean(prices[-periods:]))  # Simplified EMA
        return None
    
    def calculate_rsi(self, periods: int = 14) -> Optional[float]:
        """Calculate Relative Strength Index."""
        prices = self.get_price_for_indicators(periods + 1)
        if len(prices) < periods + 1:
            return None
        
        deltas = np.diff(prices)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        avg_gain = np.mean(gains[-periods:])
        avg_loss = np.mean(losses[-periods:])
        
        if avg_loss == 0:
            return 100.0
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return float(rsi)
    
    def calculate_momentum(self, periods: int = 14) -> Optional[float]:
        """Calculate momentum (rate of change)."""
        prices = self.get_price_for_indicators(periods + 1)
        if len(prices) < periods + 1:
            return None
        
        return (prices[-1] - prices[-periods - 1]) / prices[-periods - 1]


# Singleton instance
price_service = PriceService()



