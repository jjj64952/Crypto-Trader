"""
Tests for strategy runner and trading logic.
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.strategies.base import Signal, StrategySignal
from app.strategies.ma_crossover import MACrossoverStrategy
from app.strategies.momentum import MomentumStrategy
from app.strategies.rsi import RSIStrategy
from app.strategies.breakout import BreakoutStrategy
from app.clients.gmx import GMXClient


class TestMACrossoverStrategy:
    """Test MA Crossover Strategy."""
    
    def test_initialization(self):
        params = {"fast_period": 5, "slow_period": 10, "signal_threshold": 0.001}
        strategy = MACrossoverStrategy(params)
        
        assert strategy.fast_period == 5
        assert strategy.slow_period == 10
        assert strategy.signal_threshold == 0.001
    
    def test_required_history_periods(self):
        params = {"fast_period": 10, "slow_period": 20}
        strategy = MACrossoverStrategy(params)
        
        assert strategy.get_required_history_periods() == 25  # slow + 5


class TestMomentumStrategy:
    """Test Momentum Strategy."""
    
    def test_initialization(self):
        params = {"lookback_period": 14, "upper_threshold": 0.03, "lower_threshold": -0.03}
        strategy = MomentumStrategy(params)
        
        assert strategy.lookback_period == 14
        assert strategy.upper_threshold == 0.03
        assert strategy.lower_threshold == -0.03
    
    def test_required_history_periods(self):
        params = {"lookback_period": 20}
        strategy = MomentumStrategy(params)
        
        assert strategy.get_required_history_periods() == 25


class TestRSIStrategy:
    """Test RSI Strategy."""
    
    def test_initialization(self):
        params = {"period": 14, "overbought": 75, "oversold": 25}
        strategy = RSIStrategy(params)
        
        assert strategy.period == 14
        assert strategy.overbought == 75
        assert strategy.oversold == 25
    
    def test_rsi_calculation_all_gains(self):
        strategy = RSIStrategy({"period": 3})
        # Monotonically increasing prices = RSI 100
        prices = [1.0, 1.1, 1.2, 1.3, 1.4]
        rsi = strategy._calculate_rsi(prices)
        assert rsi == 100.0
    
    def test_rsi_calculation_mixed(self):
        strategy = RSIStrategy({"period": 3})
        prices = [1.0, 1.1, 1.05, 1.15, 1.10]
        rsi = strategy._calculate_rsi(prices)
        assert rsi is not None
        assert 0 <= rsi <= 100


class TestBreakoutStrategy:
    """Test Breakout Strategy."""
    
    def test_initialization(self):
        params = {"lookback_period": 20, "breakout_threshold": 0.02}
        strategy = BreakoutStrategy(params)
        
        assert strategy.lookback_period == 20
        assert strategy.breakout_threshold == 0.02


class TestGMXClient:
    """Test GMX Client calculations."""
    
    def test_position_fee_calculation(self):
        client = GMXClient()
        
        # 0.1% fee on $1000 position
        fee = client.get_position_fee(1000.0)
        assert fee == 1.0  # $1
    
    def test_liquidation_price_long(self):
        client = GMXClient()
        
        liq_price = client.get_liquidation_price(
            entry_price=100.0,
            is_long=True,
            leverage=10.0,
            collateral=100.0,
        )
        # With 10x leverage, ~9.5% move against = liquidation
        assert liq_price < 100.0
        assert liq_price > 90.0
    
    def test_liquidation_price_short(self):
        client = GMXClient()
        
        liq_price = client.get_liquidation_price(
            entry_price=100.0,
            is_long=False,
            leverage=10.0,
            collateral=100.0,
        )
        # Short liquidation is above entry
        assert liq_price > 100.0
        assert liq_price < 110.0
    
    def test_pnl_calculation_long_profit(self):
        client = GMXClient()
        
        result = client.calculate_pnl(
            entry_price=100.0,
            current_price=110.0,
            size_usd=1000.0,
            is_long=True,
        )
        
        assert result["pnl"] == 100.0  # 10% gain on $1000
        assert result["pnl_percent"] == 10.0
    
    def test_pnl_calculation_long_loss(self):
        client = GMXClient()
        
        result = client.calculate_pnl(
            entry_price=100.0,
            current_price=90.0,
            size_usd=1000.0,
            is_long=True,
        )
        
        assert result["pnl"] == -100.0  # 10% loss
        assert result["pnl_percent"] == -10.0
    
    def test_pnl_calculation_short_profit(self):
        client = GMXClient()
        
        result = client.calculate_pnl(
            entry_price=100.0,
            current_price=90.0,
            size_usd=1000.0,
            is_long=False,
        )
        
        assert result["pnl"] == 100.0  # 10% gain for short
        assert result["pnl_percent"] == 10.0
    
    def test_pnl_calculation_short_loss(self):
        client = GMXClient()
        
        result = client.calculate_pnl(
            entry_price=100.0,
            current_price=110.0,
            size_usd=1000.0,
            is_long=False,
        )
        
        assert result["pnl"] == -100.0  # 10% loss for short


class TestStrategySignal:
    """Test StrategySignal dataclass."""
    
    def test_signal_creation(self):
        signal = StrategySignal(
            signal=Signal.LONG,
            confidence=0.8,
            reason="Test signal",
            suggested_size_percent=0.5,
        )
        
        assert signal.signal == Signal.LONG
        assert signal.confidence == 0.8
        assert signal.reason == "Test signal"
        assert signal.suggested_size_percent == 0.5
        assert signal.metadata == {}
    
    def test_signal_with_metadata(self):
        signal = StrategySignal(
            signal=Signal.SHORT,
            confidence=0.7,
            reason="Test",
            metadata={"indicator": "RSI", "value": 75},
        )
        
        assert signal.metadata["indicator"] == "RSI"
        assert signal.metadata["value"] == 75



