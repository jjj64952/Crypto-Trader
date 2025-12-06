"""
GMX Client for fetching XRP/USD prices from GMX on Arbitrum.

GMX uses Chainlink price feeds and has a Reader contract that provides
access to market prices. For XRP/USD on GMX V1, we query the Vault contract.
"""
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from web3 import Web3
from web3.providers import HTTPProvider
import httpx

from app.config import get_settings

settings = get_settings()

# GMX Vault ABI (minimal for price queries)
VAULT_ABI = [
    {
        "inputs": [{"internalType": "address", "name": "_token", "type": "address"}],
        "name": "getMinPrice",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "_token", "type": "address"}],
        "name": "getMaxPrice",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
]

# Reader ABI for position info
READER_ABI = [
    {
        "inputs": [
            {"internalType": "address", "name": "_vault", "type": "address"},
            {"internalType": "address", "name": "_account", "type": "address"},
            {"internalType": "address[]", "name": "_collateralTokens", "type": "address[]"},
            {"internalType": "address[]", "name": "_indexTokens", "type": "address[]"},
            {"internalType": "bool[]", "name": "_isLong", "type": "bool[]"}
        ],
        "name": "getPositions",
        "outputs": [{"internalType": "uint256[]", "name": "", "type": "uint256[]"}],
        "stateMutability": "view",
        "type": "function"
    },
]


class GMXClient:
    """Client for interacting with GMX smart contracts on Arbitrum."""
    
    def __init__(self):
        self.w3 = Web3(HTTPProvider(settings.arbitrum_rpc_url))
        self.vault_address = Web3.to_checksum_address(settings.gmx_vault_address)
        self.reader_address = Web3.to_checksum_address(settings.gmx_reader_address)
        self.xrp_token = Web3.to_checksum_address(settings.xrp_token_address)
        
        self.vault_contract = self.w3.eth.contract(
            address=self.vault_address,
            abi=VAULT_ABI
        )
        self.reader_contract = self.w3.eth.contract(
            address=self.reader_address,
            abi=READER_ABI
        )
        
        # Cache for the latest price
        self._last_price: Optional[float] = None
        self._last_fetch_time: Optional[datetime] = None
        
        # Fallback: use public price APIs if GMX direct call fails
        self._use_fallback = False
    
    async def get_xrp_price(self) -> Dict[str, Any]:
        """
        Get the current XRP/USD price from GMX.
        
        Returns:
            Dict with price data including min_price, max_price, mark_price
        """
        try:
            # Try GMX vault first
            return await self._get_price_from_vault()
        except Exception as e:
            print(f"GMX vault query failed: {e}, using fallback")
            return await self._get_price_fallback()
    
    async def _get_price_from_vault(self) -> Dict[str, Any]:
        """Query GMX Vault contract for XRP price."""
        loop = asyncio.get_event_loop()
        
        # Run synchronous web3 calls in executor
        min_price_raw = await loop.run_in_executor(
            None,
            self.vault_contract.functions.getMinPrice(self.xrp_token).call
        )
        max_price_raw = await loop.run_in_executor(
            None,
            self.vault_contract.functions.getMaxPrice(self.xrp_token).call
        )
        
        # GMX prices are in 30 decimals
        min_price = min_price_raw / (10 ** 30)
        max_price = max_price_raw / (10 ** 30)
        mark_price = (min_price + max_price) / 2
        
        self._last_price = mark_price
        self._last_fetch_time = datetime.utcnow()
        
        return {
            "symbol": "XRP/USD",
            "min_price": min_price,
            "max_price": max_price,
            "mark_price": mark_price,
            "timestamp": self._last_fetch_time,
            "source": "gmx_vault",
        }
    
    async def _get_price_fallback(self) -> Dict[str, Any]:
        """
        Fallback to public price APIs when GMX direct query fails.
        Uses CoinGecko API as fallback.
        """
        async with httpx.AsyncClient() as client:
            try:
                # CoinGecko free API
                response = await client.get(
                    "https://api.coingecko.com/api/v3/simple/price",
                    params={"ids": "ripple", "vs_currencies": "usd"},
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                price = data["ripple"]["usd"]
                
                self._last_price = price
                self._last_fetch_time = datetime.utcnow()
                
                return {
                    "symbol": "XRP/USD",
                    "min_price": price * 0.9995,  # Simulate spread
                    "max_price": price * 1.0005,
                    "mark_price": price,
                    "timestamp": self._last_fetch_time,
                    "source": "coingecko_fallback",
                }
            except Exception as e:
                # If all else fails, return cached price or a placeholder
                if self._last_price is not None:
                    return {
                        "symbol": "XRP/USD",
                        "min_price": self._last_price * 0.9995,
                        "max_price": self._last_price * 1.0005,
                        "mark_price": self._last_price,
                        "timestamp": self._last_fetch_time or datetime.utcnow(),
                        "source": "cache",
                    }
                raise RuntimeError(f"Failed to fetch XRP price: {e}")
    
    def get_position_fee(self, size_usd: float) -> float:
        """
        Calculate the position fee for opening/closing a position on GMX.
        
        Args:
            size_usd: Position size in USD
            
        Returns:
            Fee amount in USD
        """
        fee_bps = settings.gmx_position_fee_bps
        return size_usd * fee_bps / 10000
    
    def get_liquidation_price(
        self,
        entry_price: float,
        is_long: bool,
        leverage: float,
        collateral: float,
    ) -> float:
        """
        Calculate the liquidation price for a position.
        
        GMX liquidates when losses exceed collateral minus fees.
        Using simplified calculation: ~95% loss threshold.
        
        Args:
            entry_price: Entry price of the position
            is_long: True for long, False for short
            leverage: Leverage multiplier
            collateral: Collateral in USD
            
        Returns:
            Liquidation price
        """
        # Max loss is when position value drops by ~95% of collateral
        max_loss_percent = 0.95 / leverage
        
        if is_long:
            liq_price = entry_price * (1 - max_loss_percent)
        else:
            liq_price = entry_price * (1 + max_loss_percent)
        
        return liq_price
    
    def calculate_pnl(
        self,
        entry_price: float,
        current_price: float,
        size_usd: float,
        is_long: bool,
    ) -> Dict[str, float]:
        """
        Calculate unrealized PnL for a position.
        
        Args:
            entry_price: Entry price
            current_price: Current mark price
            size_usd: Position size in USD
            is_long: True for long, False for short
            
        Returns:
            Dict with pnl and pnl_percent
        """
        price_delta = current_price - entry_price
        if not is_long:
            price_delta = -price_delta
        
        pnl_percent = price_delta / entry_price
        pnl = size_usd * pnl_percent
        
        return {
            "pnl": pnl,
            "pnl_percent": pnl_percent * 100,
        }


# Singleton instance
gmx_client = GMXClient()



