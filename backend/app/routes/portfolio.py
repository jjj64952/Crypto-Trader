from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List, Optional
from datetime import datetime, timedelta
import numpy as np

from app.db import get_db, Scenario, Position, EquitySnapshot, PositionStatus
from app.schemas.portfolio import PortfolioMetrics, PerformanceSummary, TradeLog, TradeLogEntry, EquityPoint

router = APIRouter()


@router.get("/metrics/{scenario_id}", response_model=PortfolioMetrics)
async def get_portfolio_metrics(
    scenario_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get detailed portfolio metrics for a scenario."""
    result = await db.execute(
        select(Scenario)
        .options(selectinload(Scenario.positions), selectinload(Scenario.equity_snapshots))
        .where(Scenario.id == scenario_id)
    )
    scenario = result.scalar_one_or_none()
    
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
    positions = scenario.positions
    closed_positions = [p for p in positions if p.status != PositionStatus.OPEN]
    open_positions = [p for p in positions if p.status == PositionStatus.OPEN]
    
    # Basic metrics
    total_pnl = sum(p.pnl for p in closed_positions)
    total_pnl_percent = (total_pnl / scenario.initial_capital * 100) if scenario.initial_capital > 0 else 0
    
    winning_positions = [p for p in closed_positions if p.pnl > 0]
    losing_positions = [p for p in closed_positions if p.pnl <= 0]
    
    winning_trades = len(winning_positions)
    losing_trades = len(losing_positions)
    total_trades = len(closed_positions)
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    # Average win/loss
    avg_win = np.mean([p.pnl for p in winning_positions]) if winning_positions else 0
    avg_loss = np.mean([p.pnl for p in losing_positions]) if losing_positions else 0
    
    # Profit factor
    total_wins = sum(p.pnl for p in winning_positions)
    total_losses = abs(sum(p.pnl for p in losing_positions))
    profit_factor = (total_wins / total_losses) if total_losses > 0 else None
    
    # Drawdown from equity snapshots
    equity_values = [s.equity for s in sorted(scenario.equity_snapshots, key=lambda x: x.timestamp)]
    max_drawdown = 0.0
    max_drawdown_percent = 0.0
    
    if equity_values:
        peak = equity_values[0]
        for equity in equity_values:
            if equity > peak:
                peak = equity
            drawdown = peak - equity
            drawdown_pct = (drawdown / peak * 100) if peak > 0 else 0
            if drawdown > max_drawdown:
                max_drawdown = drawdown
                max_drawdown_percent = drawdown_pct
    
    # Sharpe ratio (simplified, using daily returns if available)
    sharpe_ratio = None
    if len(equity_values) >= 2:
        returns = np.diff(equity_values) / equity_values[:-1]
        if len(returns) > 1 and np.std(returns) > 0:
            sharpe_ratio = (np.mean(returns) / np.std(returns)) * np.sqrt(252)  # Annualized
    
    # Sortino ratio (using only negative returns for denominator)
    sortino_ratio = None
    if len(equity_values) >= 2:
        returns = np.diff(equity_values) / equity_values[:-1]
        negative_returns = returns[returns < 0]
        if len(negative_returns) > 0 and np.std(negative_returns) > 0:
            sortino_ratio = (np.mean(returns) / np.std(negative_returns)) * np.sqrt(252)
    
    # Fees
    total_gas_fees = sum(p.gas_fee for p in positions)
    total_trading_fees = sum(p.entry_fee + p.exit_fee for p in positions)
    
    return PortfolioMetrics(
        scenario_id=scenario.id,
        scenario_name=scenario.name,
        initial_capital=scenario.initial_capital,
        current_equity=scenario.current_equity,
        total_pnl=total_pnl,
        total_pnl_percent=total_pnl_percent,
        total_trades=total_trades,
        open_positions=len(open_positions),
        winning_trades=winning_trades,
        losing_trades=losing_trades,
        win_rate=win_rate,
        average_win=avg_win,
        average_loss=avg_loss,
        profit_factor=profit_factor,
        max_drawdown=max_drawdown,
        max_drawdown_percent=max_drawdown_percent,
        sharpe_ratio=sharpe_ratio,
        sortino_ratio=sortino_ratio,
        total_gas_fees=total_gas_fees,
        total_trading_fees=total_trading_fees,
    )


@router.get("/performance/{scenario_id}", response_model=PerformanceSummary)
async def get_performance_summary(
    scenario_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get performance summary including equity curve."""
    result = await db.execute(
        select(Scenario)
        .options(selectinload(Scenario.positions), selectinload(Scenario.equity_snapshots))
        .where(Scenario.id == scenario_id)
    )
    scenario = result.scalar_one_or_none()
    
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
    # Build equity curve
    equity_curve = [
        EquityPoint(
            timestamp=s.timestamp,
            equity=s.equity,
            drawdown=s.drawdown,
            drawdown_percent=s.drawdown_percent,
        )
        for s in sorted(scenario.equity_snapshots, key=lambda x: x.timestamp)
    ]
    
    # Get metrics
    metrics = await get_portfolio_metrics(scenario_id, db)
    
    return PerformanceSummary(
        scenario_id=scenario.id,
        scenario_name=scenario.name,
        leverage=scenario.leverage,
        equity_curve=equity_curve,
        metrics=metrics,
    )


@router.get("/compare", response_model=List[PerformanceSummary])
async def compare_scenarios(
    scenario_ids: str = Query(..., description="Comma-separated scenario IDs"),
    db: AsyncSession = Depends(get_db),
):
    """Compare performance across multiple scenarios."""
    ids = [int(id.strip()) for id in scenario_ids.split(",")]
    
    summaries = []
    for scenario_id in ids:
        try:
            summary = await get_performance_summary(scenario_id, db)
            summaries.append(summary)
        except HTTPException:
            continue
    
    return summaries


@router.get("/trades", response_model=TradeLog)
async def get_trade_log(
    scenario_id: Optional[int] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get paginated trade log."""
    query = select(Position).options(selectinload(Position.scenario))
    
    if scenario_id:
        query = query.where(Position.scenario_id == scenario_id)
    
    # Count total
    count_query = select(func.count()).select_from(Position)
    if scenario_id:
        count_query = count_query.where(Position.scenario_id == scenario_id)
    total_result = await db.execute(count_query)
    total_count = total_result.scalar()
    
    # Get paginated results
    query = query.order_by(Position.opened_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    positions = result.scalars().all()
    
    trades = [
        TradeLogEntry(
            id=p.id,
            scenario_name=p.scenario.name,
            side=p.side.value,
            status=p.status.value,
            entry_price=p.entry_price,
            exit_price=p.exit_price,
            size_usd=p.size_usd,
            leverage=p.leverage,
            pnl=p.pnl,
            pnl_percent=p.pnl_percent,
            fees=p.entry_fee + p.exit_fee + p.gas_fee,
            opened_at=p.opened_at,
            closed_at=p.closed_at,
        )
        for p in positions
    ]
    
    return TradeLog(
        trades=trades,
        total_count=total_count,
        page=page,
        page_size=page_size,
    )



