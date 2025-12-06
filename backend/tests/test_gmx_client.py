"""
Tests for GMX client and price service.
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, timedelta

from app.clients.gmx import GMXClient
from app.services.prices import PriceService
from app.schemas.price import PriceData, PriceCandle


class TestGMXClientIntegration:
    """Integration tests for GMX client (may require network)."""
    
    @pytest.mark.asyncio
    async def test_get_xrp_price_fallback(self):
        """Test that fallback price fetching works."""
        client = GMXClient()
        
        # Force fallback by mocking vault call to fail
        with patch.object(client, '_get_price_from_vault', side_effect=Exception("RPC error")):
            with patch.object(client, '_get_price_fallback') as mock_fallback:
                mock_fallback.return_value = {
                    "symbol": "XRP/USD",
                    "min_price": 0.50,
                    "max_price": 0.51,
                    "mark_price": 0.505,
                    "timestamp": datetime.utcnow(),
                    "source": "coingecko_fallback",
                }
                
                result = await client.get_xrp_price()
                
                assert result["symbol"] == "XRP/USD"
                assert result["mark_price"] == 0.505
                mock_fallback.assert_called_once()


class TestPriceService:
    """Test PriceService functionality."""
    
    @pytest.fixture
    def price_service(self):
        return PriceService()
    
    @pytest.mark.asyncio
    async def test_get_current_price_initial(self, price_service):
        """Test getting current price when none cached."""
        with patch('app.services.prices.gmx_client') as mock_client:
            mock_client.get_xrp_price = AsyncMock(return_value={
                "symbol": "XRP/USD",
                "min_price": 0.50,
                "max_price": 0.51,
                "mark_price": 0.505,
                "timestamp": datetime.utcnow(),
                "source": "test",
            })
            
            result = await price_service.get_current_price()
            
            assert result.symbol == "XRP/USD"
            assert result.price == 0.505
    
    def test_calculate_sma_insufficient_data(self, price_service):
        """Test SMA with insufficient data."""
        result = price_service.calculate_sma(20)
        assert result is None
    
    def test_calculate_rsi_insufficient_data(self, price_service):
        """Test RSI with insufficient data."""
        result = price_service.calculate_rsi(14)
        assert result is None
    
    def test_get_price_for_indicators_empty(self, price_service):
        """Test getting prices when cache is empty."""
        prices = price_service.get_price_for_indicators(10)
        assert prices == []


class TestPriceCandle:
    """Test PriceCandle schema."""
    
    def test_candle_creation(self):
        candle = PriceCandle(
            symbol="XRP/USD",
            timestamp=datetime.utcnow(),
            open=0.50,
            high=0.52,
            low=0.49,
            close=0.51,
            volume=1000000.0,
        )
        
        assert candle.symbol == "XRP/USD"
        assert candle.open == 0.50
        assert candle.high == 0.52
        assert candle.low == 0.49
        assert candle.close == 0.51
    
    def test_candle_default_volume(self):
        candle = PriceCandle(
            symbol="XRP/USD",
            timestamp=datetime.utcnow(),
            open=0.50,
            high=0.52,
            low=0.49,
            close=0.51,
        )
        
        assert candle.volume == 0.0


class TestPriceData:
    """Test PriceData schema."""
    
    def test_price_data_creation(self):
        now = datetime.utcnow()
        price = PriceData(
            symbol="XRP/USD",
            price=0.505,
            timestamp=now,
            source="gmx",
        )
        
        assert price.symbol == "XRP/USD"
        assert price.price == 0.505
        assert price.source == "gmx"
    
    def test_price_data_default_source(self):
        price = PriceData(
            symbol="XRP/USD",
            price=0.505,
            timestamp=datetime.utcnow(),
        )
        
        assert price.source == "gmx"



