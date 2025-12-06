from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List

from app.db import get_db, Scenario, Strategy, Position, PositionStatus
from app.schemas.scenario import ScenarioCreate, ScenarioUpdate, ScenarioResponse, ScenarioWithMetrics
from app.services.strategy_runner import strategy_runner

router = APIRouter()


@router.get("/", response_model=List[ScenarioResponse])
async def list_scenarios(
    strategy_id: int = None,
    running_only: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """List all scenarios, optionally filtered by strategy."""
    query = select(Scenario)
    if strategy_id:
        query = query.where(Scenario.strategy_id == strategy_id)
    if running_only:
        query = query.where(Scenario.is_running == True)
    query = query.order_by(Scenario.created_at.desc())
    
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=ScenarioResponse, status_code=status.HTTP_201_CREATED)
async def create_scenario(
    scenario_data: ScenarioCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new scenario for a strategy."""
    # Verify strategy exists
    result = await db.execute(select(Strategy).where(Strategy.id == scenario_data.strategy_id))
    strategy = result.scalar_one_or_none()
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    scenario = Scenario(
        strategy_id=scenario_data.strategy_id,
        name=scenario_data.name,
        initial_capital=scenario_data.initial_capital,
        leverage=scenario_data.leverage,
        current_equity=scenario_data.initial_capital,
    )
    
    db.add(scenario)
    await db.commit()
    await db.refresh(scenario)
    
    return scenario


@router.get("/{scenario_id}", response_model=ScenarioWithMetrics)
async def get_scenario(
    scenario_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific scenario with performance metrics."""
    result = await db.execute(
        select(Scenario)
        .options(selectinload(Scenario.positions))
        .where(Scenario.id == scenario_id)
    )
    scenario = result.scalar_one_or_none()
    
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
    # Calculate metrics
    positions = scenario.positions
    closed_positions = [p for p in positions if p.status != PositionStatus.OPEN]
    
    total_pnl = sum(p.pnl for p in closed_positions)
    total_pnl_percent = (total_pnl / scenario.initial_capital * 100) if scenario.initial_capital > 0 else 0
    
    winning_trades = len([p for p in closed_positions if p.pnl > 0])
    losing_trades = len([p for p in closed_positions if p.pnl <= 0])
    total_trades = len(closed_positions)
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    total_gas_fees = sum(p.gas_fee for p in positions)
    total_trading_fees = sum(p.entry_fee + p.exit_fee for p in positions)
    
    return ScenarioWithMetrics(
        id=scenario.id,
        strategy_id=scenario.strategy_id,
        name=scenario.name,
        initial_capital=scenario.initial_capital,
        leverage=scenario.leverage,
        current_equity=scenario.current_equity,
        is_running=scenario.is_running,
        created_at=scenario.created_at,
        updated_at=scenario.updated_at,
        total_pnl=total_pnl,
        total_pnl_percent=total_pnl_percent,
        total_trades=total_trades,
        winning_trades=winning_trades,
        losing_trades=losing_trades,
        win_rate=win_rate,
        max_drawdown=0.0,  # TODO: Calculate from equity snapshots
        max_drawdown_percent=0.0,
        total_gas_fees=total_gas_fees,
        total_trading_fees=total_trading_fees,
    )


@router.patch("/{scenario_id}", response_model=ScenarioResponse)
async def update_scenario(
    scenario_id: int,
    scenario_update: ScenarioUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a scenario."""
    result = await db.execute(select(Scenario).where(Scenario.id == scenario_id))
    scenario = result.scalar_one_or_none()
    
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
    update_data = scenario_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(scenario, field, value)
    
    await db.commit()
    await db.refresh(scenario)
    
    return scenario


@router.post("/{scenario_id}/start", response_model=ScenarioResponse)
async def start_scenario(
    scenario_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Start running a scenario."""
    result = await db.execute(
        select(Scenario)
        .options(selectinload(Scenario.strategy))
        .where(Scenario.id == scenario_id)
    )
    scenario = result.scalar_one_or_none()
    
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
    if scenario.is_running:
        raise HTTPException(status_code=400, detail="Scenario is already running")
    
    scenario.is_running = True
    await db.commit()
    await db.refresh(scenario)
    
    # Start strategy runner for this scenario
    await strategy_runner.start_scenario(scenario_id)
    
    return scenario


@router.post("/{scenario_id}/stop", response_model=ScenarioResponse)
async def stop_scenario(
    scenario_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Stop a running scenario."""
    result = await db.execute(select(Scenario).where(Scenario.id == scenario_id))
    scenario = result.scalar_one_or_none()
    
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
    if not scenario.is_running:
        raise HTTPException(status_code=400, detail="Scenario is not running")
    
    # Stop strategy runner for this scenario
    await strategy_runner.stop_scenario(scenario_id)
    
    scenario.is_running = False
    await db.commit()
    await db.refresh(scenario)
    
    return scenario


@router.post("/clone-with-leverage", response_model=List[ScenarioResponse])
async def clone_scenario_with_leverage(
    strategy_id: int,
    name_prefix: str,
    initial_capital: float = 1000.0,
    leverage_values: List[float] = [1.0, 2.0, 5.0, 10.0],
    db: AsyncSession = Depends(get_db),
):
    """Create multiple scenarios with different leverage values for comparison."""
    # Verify strategy exists
    result = await db.execute(select(Strategy).where(Strategy.id == strategy_id))
    strategy = result.scalar_one_or_none()
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    scenarios = []
    for lev in leverage_values:
        scenario = Scenario(
            strategy_id=strategy_id,
            name=f"{name_prefix} - {lev}x",
            initial_capital=initial_capital,
            leverage=lev,
            current_equity=initial_capital,
        )
        db.add(scenario)
        scenarios.append(scenario)
    
    await db.commit()
    
    for s in scenarios:
        await db.refresh(s)
    
    return scenarios


@router.delete("/{scenario_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scenario(
    scenario_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a scenario and its associated data."""
    result = await db.execute(select(Scenario).where(Scenario.id == scenario_id))
    scenario = result.scalar_one_or_none()
    
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    
    if scenario.is_running:
        await strategy_runner.stop_scenario(scenario_id)
    
    await db.delete(scenario)
    await db.commit()



