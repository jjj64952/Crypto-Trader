from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Application
    app_name: str = "GMX Paper Trader"
    debug: bool = False

    # GMX / Arbitrum RPC
    arbitrum_rpc_url: str = "https://arb1.arbitrum.io/rpc"
    gmx_reader_address: str = "0xf60becbba223EEA9495Da3f606753867eC10d139"
    gmx_vault_address: str = "0x489ee077994B6658eAfA855C308275EAd8097C4A"
    gmx_position_router_address: str = "0xb87a436B93fFE9D75c5cFA7bAcFff96430b09868"

    # XRP/USD Market on GMX
    xrp_token_address: str = "0xc14e065b0067dE91534e032868f5Ac6ecf2c6868"

    # Paper Trading Defaults
    default_capital: float = 1000.0
    default_leverage: float = 1.0
    max_leverage: float = 50.0

    # Gas Fee Simulation (in USD)
    simulated_gas_fee_open: float = 1.50
    simulated_gas_fee_close: float = 1.50
    simulated_gas_fee_update: float = 0.80

    # GMX Trading Fees
    gmx_position_fee_bps: int = 10  # 0.1%
    gmx_swap_fee_bps: int = 30  # 0.3%

    # Price polling
    price_poll_interval_seconds: int = 5
    candle_cache_size: int = 1000

    # Database
    database_url: str = "sqlite+aiosqlite:///./paper_trader.db"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()



