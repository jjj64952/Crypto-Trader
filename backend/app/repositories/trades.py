"""
Trades Repository

Data access layer for trade/position operations.
"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db import Position, Scenario, EquitySnapshot, PositionStatus, PositionSide


class TradesRepository:
    """Repository for trade data operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_position(self, position_id: int) -> Optional[Position]:
        """Get a position by ID."""
        result = await self.db.execute(
            select(Position).where(Position.id == position_id)
        )
        return result.scalar_one_or_none()
    
    async def get_open_positions(self, scenario_id: int) -> List[Position]:
        """Get all open positions for a scenario."""
        result = await self.db.execute(
            select(Position)
            .where(Position.scenario_id == scenario_id)
            .where(Position.status == PositionStatus.OPEN)
        )
        return list(result.scalars().all())
    
    async def get_positions_by_scenario(
        self,
        scenario_id: int,
        status: Optional[PositionStatus] = None,
        limit: int = 100,
    ) -> List[Position]:
        """Get positions for a scenario with optional status filter."""
        query = select(Position).where(Position.scenario_id == scenario_id)
        
        if status:
            query = query.where(Position.status == status)
        
        query = query.order_by(Position.opened_at.desc()).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_scenario_stats(self, scenario_id: int) -> dict:
        """Get aggregated statistics for a scenario."""
        # Total trades
        total_result = await self.db.execute(
            select(func.count())
            .select_from(Position)
            .where(Position.scenario_id == scenario_id)
            .where(Position.status != PositionStatus.OPEN)
        )
        total_trades = total_result.scalar() or 0
        
        # Winning trades
        winning_result = await self.db.execute(
            select(func.count())
            .select_from(Position)
            .where(Position.scenario_id == scenario_id)
            .where(Position.status != PositionStatus.OPEN)
            .where(Position.pnl > 0)
        )
        winning_trades = winning_result.scalar() or 0
        
        # Total PnL
        pnl_result = await self.db.execute(
            select(func.sum(Position.pnl))
            .where(Position.scenario_id == scenario_id)
            .where(Position.status != PositionStatus.OPEN)
        )
        total_pnl = pnl_result.scalar() or 0.0
        
        # Total fees
        fees_result = await self.db.execute(
            select(
                func.sum(Position.entry_fee + Position.exit_fee).label("trading_fees"),
                func.sum(Position.gas_fee).label("gas_fees"),
            )
            .where(Position.scenario_id == scenario_id)
        )
        fees = fees_result.one()
        
        # Average trade metrics
        avg_result = await self.db.execute(
            select(
                func.avg(Position.pnl).label("avg_pnl"),
                func.avg(Position.pnl_percent).label("avg_pnl_percent"),
            )
            .where(Position.scenario_id == scenario_id)
            .where(Position.status != PositionStatus.OPEN)
        )
        avgs = avg_result.one()
        
        return {
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": total_trades - winning_trades,
            "win_rate": (winning_trades / total_trades * 100) if total_trades > 0 else 0,
            "total_pnl": float(total_pnl),
            "trading_fees": float(fees.trading_fees or 0),
            "gas_fees": float(fees.gas_fees or 0),
            "avg_pnl": float(avgs.avg_pnl or 0),
            "avg_pnl_percent": float(avgs.avg_pnl_percent or 0),
        }
    
    async def get_equity_curve(
        self,
        scenario_id: int,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[EquitySnapshot]:
        """Get equity curve data for a scenario."""
        query = select(EquitySnapshot).where(EquitySnapshot.scenario_id == scenario_id)
        
        if start_time:
            query = query.where(EquitySnapshot.timestamp >= start_time)
        if end_time:
            query = query.where(EquitySnapshot.timestamp <= end_time)
        
        query = query.order_by(EquitySnapshot.timestamp)
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_max_drawdown(self, scenario_id: int) -> dict:
        """Calculate maximum drawdown for a scenario."""
        result = await self.db.execute(
            select(
                func.max(EquitySnapshot.drawdown).label("max_drawdown"),
                func.max(EquitySnapshot.drawdown_percent).label("max_drawdown_percent"),
            )
            .where(EquitySnapshot.scenario_id == scenario_id)
        )
        data = result.one()
        
        return {
            "max_drawdown": float(data.max_drawdown or 0),
            "max_drawdown_percent": float(data.max_drawdown_percent or 0),
        }
    
    async def create_position(
        self,
        scenario_id: int,
        side: PositionSide,
        entry_price: float,
        size_usd: float,
        collateral: float,
        leverage: float,
        liquidation_price: float,
        entry_fee: float = 0.0,
        gas_fee: float = 0.0,
    ) -> Position:
        """Create a new position."""
        position = Position(
            scenario_id=scenario_id,
            side=side,
            status=PositionStatus.OPEN,
            entry_price=entry_price,
            size_usd=size_usd,
            collateral=collateral,
            leverage=leverage,
            liquidation_price=liquidation_price,
            entry_fee=entry_fee,
            gas_fee=gas_fee,
        )
        self.db.add(position)
        await self.db.flush()
        return position
    
    async def close_position(
        self,
        position: Position,
        exit_price: float,
        pnl: float,
        pnl_percent: float,
        exit_fee: float = 0.0,
        gas_fee: float = 0.0,
        status: PositionStatus = PositionStatus.CLOSED,
    ):
        """Close an existing position."""
        position.exit_price = exit_price
        position.pnl = pnl
        position.pnl_percent = pnl_percent
        position.exit_fee = exit_fee
        position.gas_fee += gas_fee
        position.status = status
        position.closed_at = datetime.utcnow()
        await self.db.flush()
    
    async def add_equity_snapshot(
        self,
        scenario_id: int,
        equity: float,
        drawdown: float = 0.0,
        drawdown_percent: float = 0.0,
    ) -> EquitySnapshot:
        """Add an equity snapshot."""
        snapshot = EquitySnapshot(
            scenario_id=scenario_id,
            equity=equity,
            drawdown=drawdown,
            drawdown_percent=drawdown_percent,
        )
        self.db.add(snapshot)
        await self.db.flush()
        return snapshot



