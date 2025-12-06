from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.config import get_settings

settings = get_settings()

engine = create_async_engine(settings.database_url, echo=settings.debug)
async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class PositionSide(enum.Enum):
    LONG = "long"
    SHORT = "short"


class PositionStatus(enum.Enum):
    OPEN = "open"
    CLOSED = "closed"
    LIQUIDATED = "liquidated"


class Strategy(Base):
    __tablename__ = "strategies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    strategy_type = Column(String, nullable=False)  # e.g., "ma_crossover", "momentum", "custom"
    parameters = Column(String, nullable=False)  # JSON string of strategy params
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    scenarios = relationship("Scenario", back_populates="strategy")


class Scenario(Base):
    __tablename__ = "scenarios"

    id = Column(Integer, primary_key=True, index=True)
    strategy_id = Column(Integer, ForeignKey("strategies.id"), nullable=False)
    name = Column(String, nullable=False)
    initial_capital = Column(Float, default=1000.0)
    leverage = Column(Float, default=1.0)
    current_equity = Column(Float, default=1000.0)
    is_running = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    strategy = relationship("Strategy", back_populates="scenarios")
    positions = relationship("Position", back_populates="scenario")
    equity_snapshots = relationship("EquitySnapshot", back_populates="scenario")


class Position(Base):
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("scenarios.id"), nullable=False)
    side = Column(SQLEnum(PositionSide), nullable=False)
    status = Column(SQLEnum(PositionStatus), default=PositionStatus.OPEN)
    entry_price = Column(Float, nullable=False)
    exit_price = Column(Float, nullable=True)
    size_usd = Column(Float, nullable=False)  # Notional size
    collateral = Column(Float, nullable=False)
    leverage = Column(Float, nullable=False)
    liquidation_price = Column(Float, nullable=False)
    entry_fee = Column(Float, default=0.0)
    exit_fee = Column(Float, default=0.0)
    gas_fee = Column(Float, default=0.0)
    funding_fee = Column(Float, default=0.0)
    pnl = Column(Float, default=0.0)
    pnl_percent = Column(Float, default=0.0)
    opened_at = Column(DateTime, default=datetime.utcnow)
    closed_at = Column(DateTime, nullable=True)

    scenario = relationship("Scenario", back_populates="positions")


class EquitySnapshot(Base):
    __tablename__ = "equity_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("scenarios.id"), nullable=False)
    equity = Column(Float, nullable=False)
    drawdown = Column(Float, default=0.0)
    drawdown_percent = Column(Float, default=0.0)
    timestamp = Column(DateTime, default=datetime.utcnow)

    scenario = relationship("Scenario", back_populates="equity_snapshots")


class PriceCandle(Base):
    __tablename__ = "price_candles"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, default=0.0)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db() -> AsyncSession:
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()



