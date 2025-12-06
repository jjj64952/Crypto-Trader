"""
Strategy Runner Service

Manages the execution of trading strategies for paper trading scenarios.
Handles position opening/closing, fee calculation, and equity tracking.
"""
import asyncio
import json
from datetime import datetime
from typing import Dict, Optional, Type
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.config import get_settings
from app.db import async_session_maker, Scenario, Strategy, Position, EquitySnapshot, PositionSide, PositionStatus
from app.clients.gmx import gmx_client
from app.services.prices import price_service
from app.strategies.base import BaseStrategy, Signal, StrategySignal
from app.strategies.ma_crossover import MACrossoverStrategy
from app.strategies.momentum import MomentumStrategy
from app.strategies.rsi import RSIStrategy
from app.strategies.breakout import BreakoutStrategy

settings = get_settings()

# Strategy type mapping
STRATEGY_CLASSES: Dict[str, Type[BaseStrategy]] = {
    "ma_crossover": MACrossoverStrategy,
    "momentum": MomentumStrategy,
    "rsi": RSIStrategy,
    "breakout": BreakoutStrategy,
}


class StrategyRunner:
    """Manages paper trading strategy execution."""
    
    def __init__(self):
        self._running_scenarios: Dict[int, asyncio.Task] = {}
        self._strategy_instances: Dict[int, BaseStrategy] = {}
    
    async def start_scenario(self, scenario_id: int):
        """Start running a scenario."""
        if scenario_id in self._running_scenarios:
            return
        
        task = asyncio.create_task(self._run_scenario_loop(scenario_id))
        self._running_scenarios[scenario_id] = task
    
    async def stop_scenario(self, scenario_id: int):
        """Stop a running scenario."""
        if scenario_id in self._running_scenarios:
            self._running_scenarios[scenario_id].cancel()
            try:
                await self._running_scenarios[scenario_id]
            except asyncio.CancelledError:
                pass
            del self._running_scenarios[scenario_id]
        
        if scenario_id in self._strategy_instances:
            del self._strategy_instances[scenario_id]
    
    async def _run_scenario_loop(self, scenario_id: int):
        """Main loop for running a scenario's strategy."""
        try:
            while True:
                await self._evaluate_and_execute(scenario_id)
                await asyncio.sleep(settings.price_poll_interval_seconds)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            print(f"Error in scenario {scenario_id}: {e}")
    
    async def _evaluate_and_execute(self, scenario_id: int):
        """Evaluate strategy and execute trades if needed."""
        async with async_session_maker() as db:
            # Get scenario with strategy
            result = await db.execute(
                select(Scenario)
                .options(selectinload(Scenario.strategy), selectinload(Scenario.positions))
                .where(Scenario.id == scenario_id)
            )
            scenario = result.scalar_one_or_none()
            
            if not scenario or not scenario.is_running:
                return
            
            # Get or create strategy instance
            strategy = await self._get_strategy_instance(scenario)
            if not strategy:
                return
            
            # Get current price
            price_data = await price_service.get_current_price()
            current_price = price_data.price
            
            if current_price <= 0:
                return
            
            # Check for open positions
            open_positions = [p for p in scenario.positions if p.status == PositionStatus.OPEN]
            has_open_position = len(open_positions) > 0
            position_side = open_positions[0].side.value if has_open_position else None
            
            # Check for liquidation on open positions
            if has_open_position:
                for pos in open_positions:
                    if await self._check_liquidation(pos, current_price, scenario, db):
                        has_open_position = False
                        position_side = None
            
            # Evaluate strategy
            signal = await strategy.evaluate(current_price, has_open_position, position_side)
            
            # Execute based on signal
            await self._execute_signal(signal, scenario, current_price, open_positions, db)
            
            # Record equity snapshot
            await self._record_equity_snapshot(scenario, db)
            
            await db.commit()
    
    async def _get_strategy_instance(self, scenario: Scenario) -> Optional[BaseStrategy]:
        """Get or create a strategy instance for the scenario."""
        if scenario.id in self._strategy_instances:
            return self._strategy_instances[scenario.id]
        
        strategy_type = scenario.strategy.strategy_type
        if strategy_type not in STRATEGY_CLASSES:
            print(f"Unknown strategy type: {strategy_type}")
            return None
        
        parameters = json.loads(scenario.strategy.parameters)
        strategy_class = STRATEGY_CLASSES[strategy_type]
        instance = strategy_class(parameters)
        
        self._strategy_instances[scenario.id] = instance
        return instance
    
    async def _execute_signal(
        self,
        signal: StrategySignal,
        scenario: Scenario,
        current_price: float,
        open_positions: list,
        db,
    ):
        """Execute a trading signal."""
        if signal.signal == Signal.HOLD:
            return
        
        if signal.signal in (Signal.LONG, Signal.SHORT):
            if not open_positions:
                await self._open_position(
                    scenario=scenario,
                    side=PositionSide.LONG if signal.signal == Signal.LONG else PositionSide.SHORT,
                    price=current_price,
                    size_percent=signal.suggested_size_percent,
                    db=db,
                )
        
        elif signal.signal in (Signal.CLOSE_LONG, Signal.CLOSE_SHORT):
            for pos in open_positions:
                if (signal.signal == Signal.CLOSE_LONG and pos.side == PositionSide.LONG) or \
                   (signal.signal == Signal.CLOSE_SHORT and pos.side == PositionSide.SHORT):
                    await self._close_position(pos, current_price, scenario, db)
    
    async def _open_position(
        self,
        scenario: Scenario,
        side: PositionSide,
        price: float,
        size_percent: float,
        db,
    ):
        """Open a new position."""
        # Calculate position size
        available_capital = scenario.current_equity
        collateral = available_capital * size_percent
        size_usd = collateral * scenario.leverage
        
        # Calculate fees
        entry_fee = gmx_client.get_position_fee(size_usd)
        gas_fee = settings.simulated_gas_fee_open
        
        # Deduct fees from collateral
        collateral_after_fees = collateral - entry_fee - gas_fee
        if collateral_after_fees <= 0:
            print(f"Insufficient collateral after fees for scenario {scenario.id}")
            return
        
        # Calculate liquidation price
        liq_price = gmx_client.get_liquidation_price(
            entry_price=price,
            is_long=(side == PositionSide.LONG),
            leverage=scenario.leverage,
            collateral=collateral_after_fees,
        )
        
        # Create position
        position = Position(
            scenario_id=scenario.id,
            side=side,
            status=PositionStatus.OPEN,
            entry_price=price,
            size_usd=size_usd,
            collateral=collateral_after_fees,
            leverage=scenario.leverage,
            liquidation_price=liq_price,
            entry_fee=entry_fee,
            gas_fee=gas_fee,
        )
        
        db.add(position)
        
        # Update scenario equity
        scenario.current_equity -= (entry_fee + gas_fee)
        
        print(f"Opened {side.value} position for scenario {scenario.id}: "
              f"size=${size_usd:.2f}, leverage={scenario.leverage}x, entry={price:.4f}")
    
    async def _close_position(
        self,
        position: Position,
        current_price: float,
        scenario: Scenario,
        db,
    ):
        """Close an existing position."""
        # Calculate PnL
        pnl_data = gmx_client.calculate_pnl(
            entry_price=position.entry_price,
            current_price=current_price,
            size_usd=position.size_usd,
            is_long=(position.side == PositionSide.LONG),
        )
        
        # Calculate exit fees
        exit_fee = gmx_client.get_position_fee(position.size_usd)
        gas_fee = settings.simulated_gas_fee_close
        
        # Net PnL after fees
        net_pnl = pnl_data["pnl"] - exit_fee - gas_fee
        
        # Update position
        position.exit_price = current_price
        position.exit_fee = exit_fee
        position.gas_fee += gas_fee
        position.pnl = net_pnl
        position.pnl_percent = (net_pnl / position.collateral) * 100
        position.status = PositionStatus.CLOSED
        position.closed_at = datetime.utcnow()
        
        # Update scenario equity
        scenario.current_equity += position.collateral + net_pnl
        
        print(f"Closed {position.side.value} position for scenario {scenario.id}: "
              f"PnL=${net_pnl:.2f} ({position.pnl_percent:.2f}%)")
    
    async def _check_liquidation(
        self,
        position: Position,
        current_price: float,
        scenario: Scenario,
        db,
    ) -> bool:
        """Check if a position should be liquidated."""
        is_liquidated = False
        
        if position.side == PositionSide.LONG:
            is_liquidated = current_price <= position.liquidation_price
        else:
            is_liquidated = current_price >= position.liquidation_price
        
        if is_liquidated:
            # Calculate remaining value (usually small after liquidation)
            remaining = position.collateral * 0.05  # 5% remaining after liquidation
            
            position.exit_price = position.liquidation_price
            position.pnl = -(position.collateral - remaining)
            position.pnl_percent = -95.0
            position.status = PositionStatus.LIQUIDATED
            position.closed_at = datetime.utcnow()
            
            # Update scenario equity
            scenario.current_equity += remaining
            
            print(f"LIQUIDATED {position.side.value} position for scenario {scenario.id} "
                  f"at price {position.liquidation_price:.4f}")
        
        return is_liquidated
    
    async def _record_equity_snapshot(self, scenario: Scenario, db):
        """Record current equity for tracking."""
        # Get peak equity for drawdown calculation
        result = await db.execute(
            select(EquitySnapshot)
            .where(EquitySnapshot.scenario_id == scenario.id)
            .order_by(EquitySnapshot.equity.desc())
            .limit(1)
        )
        peak_snapshot = result.scalar_one_or_none()
        peak_equity = peak_snapshot.equity if peak_snapshot else scenario.initial_capital
        peak_equity = max(peak_equity, scenario.current_equity)
        
        # Calculate drawdown
        drawdown = peak_equity - scenario.current_equity
        drawdown_percent = (drawdown / peak_equity * 100) if peak_equity > 0 else 0
        
        snapshot = EquitySnapshot(
            scenario_id=scenario.id,
            equity=scenario.current_equity,
            drawdown=drawdown,
            drawdown_percent=drawdown_percent,
        )
        db.add(snapshot)


# Singleton instance
strategy_runner = StrategyRunner()



