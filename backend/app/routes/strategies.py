from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import json

from app.db import get_db, Strategy
from app.schemas.strategy import StrategyCreate, StrategyUpdate, StrategyResponse

router = APIRouter()


@router.get("/", response_model=List[StrategyResponse])
async def list_strategies(
    active_only: bool = False,
    db: AsyncSession = Depends(get_db),
):
    """List all trading strategies."""
    query = select(Strategy)
    if active_only:
        query = query.where(Strategy.is_active == True)
    query = query.order_by(Strategy.created_at.desc())
    
    result = await db.execute(query)
    strategies = result.scalars().all()
    
    return [
        StrategyResponse(
            id=s.id,
            name=s.name,
            description=s.description,
            strategy_type=s.strategy_type,
            parameters=json.loads(s.parameters),
            is_active=s.is_active,
            created_at=s.created_at,
            updated_at=s.updated_at,
        )
        for s in strategies
    ]


@router.post("/", response_model=StrategyResponse, status_code=status.HTTP_201_CREATED)
async def create_strategy(
    strategy_data: StrategyCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new trading strategy."""
    params = strategy_data.parameters
    if hasattr(params, "model_dump"):
        params = params.model_dump()
    
    strategy = Strategy(
        name=strategy_data.name,
        description=strategy_data.description,
        strategy_type=strategy_data.strategy_type.value,
        parameters=json.dumps(params),
    )
    
    db.add(strategy)
    await db.commit()
    await db.refresh(strategy)
    
    return StrategyResponse(
        id=strategy.id,
        name=strategy.name,
        description=strategy.description,
        strategy_type=strategy.strategy_type,
        parameters=json.loads(strategy.parameters),
        is_active=strategy.is_active,
        created_at=strategy.created_at,
        updated_at=strategy.updated_at,
    )


@router.get("/{strategy_id}", response_model=StrategyResponse)
async def get_strategy(
    strategy_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific strategy by ID."""
    result = await db.execute(select(Strategy).where(Strategy.id == strategy_id))
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    return StrategyResponse(
        id=strategy.id,
        name=strategy.name,
        description=strategy.description,
        strategy_type=strategy.strategy_type,
        parameters=json.loads(strategy.parameters),
        is_active=strategy.is_active,
        created_at=strategy.created_at,
        updated_at=strategy.updated_at,
    )


@router.patch("/{strategy_id}", response_model=StrategyResponse)
async def update_strategy(
    strategy_id: int,
    strategy_update: StrategyUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a strategy."""
    result = await db.execute(select(Strategy).where(Strategy.id == strategy_id))
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    update_data = strategy_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        if field == "parameters" and value is not None:
            if hasattr(value, "model_dump"):
                value = json.dumps(value.model_dump())
            else:
                value = json.dumps(value)
        if field == "strategy_type" and value is not None:
            value = value.value
        setattr(strategy, field, value)
    
    await db.commit()
    await db.refresh(strategy)
    
    return StrategyResponse(
        id=strategy.id,
        name=strategy.name,
        description=strategy.description,
        strategy_type=strategy.strategy_type,
        parameters=json.loads(strategy.parameters),
        is_active=strategy.is_active,
        created_at=strategy.created_at,
        updated_at=strategy.updated_at,
    )


@router.delete("/{strategy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_strategy(
    strategy_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a strategy."""
    result = await db.execute(select(Strategy).where(Strategy.id == strategy_id))
    strategy = result.scalar_one_or_none()
    
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    await db.delete(strategy)
    await db.commit()



