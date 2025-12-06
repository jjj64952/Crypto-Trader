"use client";

import { useState } from "react";
import { Navigation } from "@/components/Navigation";
import { ScenarioTable } from "@/components/ScenarioTable";
import { EquityChart } from "@/components/EquityChart";
import { DrawdownChart } from "@/components/DrawdownChart";
import { MetricsCard, MetricsGrid } from "@/components/MetricsCard";
import { useScenarios, useScenario } from "@/hooks/useScenarios";
import { usePerformance } from "@/hooks/usePortfolio";
import { formatCurrency, formatPercent, cn } from "@/lib/utils";
import {
  DollarSign,
  TrendingUp,
  TrendingDown,
  Target,
} from "lucide-react";

export default function ScenariosPage() {
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const { data: scenarios } = useScenarios();
  const { data: scenario } = useScenario(selectedId || 0);
  const { data: performance } = usePerformance(selectedId || 0);

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-slate-100">Scenarios</h1>
        <p className="text-slate-400 mt-1 text-lg">
          Compare performance across different leverage settings
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Scenarios List */}
        <div className="lg:col-span-1">
          <div className="card sticky top-24">
            <div className="card-header">
              <h2 className="font-semibold text-slate-100">All Scenarios</h2>
            </div>
            <div className="card-body p-0">
              <div className="divide-y divide-slate-800">
                {scenarios?.map((s) => (
                  <button
                    key={s.id}
                    onClick={() => setSelectedId(s.id)}
                    className={cn(
                      "w-full p-4 text-left transition-all duration-200 hover:bg-slate-800/40",
                      selectedId === s.id 
                        ? "bg-primary/5 border-l-2 border-primary" 
                        : "border-l-2 border-transparent"
                    )}
                  >
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="font-medium text-slate-200">{s.name}</div>
                        <div className="text-xs text-slate-400 mt-0.5">
                          <span className="px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                            {s.leverage}x leverage
                          </span>
                        </div>
                      </div>
                      <div className="text-right">
                        <div className="font-mono text-sm text-slate-200">
                          {formatCurrency(s.current_equity)}
                        </div>
                        <div
                          className={cn(
                            "text-xs font-mono font-medium mt-0.5",
                            s.current_equity >= s.initial_capital
                              ? "text-success"
                              : "text-error"
                          )}
                        >
                          {formatPercent(
                            ((s.current_equity - s.initial_capital) / s.initial_capital) * 100
                          )}
                        </div>
                      </div>
                    </div>
                    {s.is_running && (
                      <div className="flex items-center gap-1.5 mt-3">
                        <span className="w-1.5 h-1.5 rounded-full bg-success animate-pulse" />
                        <span className="text-[10px] font-medium text-success uppercase tracking-wider">Running</span>
                      </div>
                    )}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Scenario Detail */}
        <div className="lg:col-span-2 space-y-6">
          {selectedId && scenario ? (
            <>
              {/* Metrics */}
              <MetricsGrid>
                <MetricsCard
                  title="Current Equity"
                  value={formatCurrency(scenario.current_equity)}
                  subtitle={`Initial: ${formatCurrency(scenario.initial_capital)}`}
                  icon={DollarSign}
                  trend={scenario.total_pnl >= 0 ? "up" : "down"}
                />
                <MetricsCard
                  title="Total PnL"
                  value={formatPercent(scenario.total_pnl_percent)}
                  subtitle={formatCurrency(scenario.total_pnl)}
                  icon={scenario.total_pnl >= 0 ? TrendingUp : TrendingDown}
                  trend={scenario.total_pnl >= 0 ? "up" : "down"}
                />
                <MetricsCard
                  title="Win Rate"
                  value={`${scenario.win_rate.toFixed(1)}%`}
                  subtitle={`${scenario.winning_trades}W / ${scenario.losing_trades}L`}
                  icon={Target}
                  trend={scenario.win_rate >= 50 ? "up" : "down"}
                />
                <MetricsCard
                  title="Max Drawdown"
                  value={formatPercent(-scenario.max_drawdown_percent)}
                  icon={TrendingDown}
                  trend="down"
                />
              </MetricsGrid>

              {/* Equity Chart */}
              <div className="card">
                <div className="card-header">
                  <h2 className="font-semibold text-slate-100">Equity Curve</h2>
                </div>
                <div className="card-body">
                  {performance?.equity_curve && (
                    <EquityChart
                      data={performance.equity_curve}
                      initialCapital={scenario.initial_capital}
                    />
                  )}
                </div>
              </div>

              {/* Drawdown Chart */}
              <div className="card">
                <div className="card-header">
                  <h2 className="font-semibold text-slate-100">Drawdown</h2>
                </div>
                <div className="card-body">
                  {performance?.equity_curve && (
                    <DrawdownChart data={performance.equity_curve} />
                  )}
                </div>
              </div>

              {/* Additional Stats */}
              <div className="card">
                <div className="card-header">
                  <h2 className="font-semibold text-slate-100">Statistics</h2>
                </div>
                <div className="card-body">
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                    <div>
                      <div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-1.5">Total Trades</div>
                      <div className="text-2xl font-bold font-mono text-slate-200">
                        {scenario.total_trades}
                      </div>
                    </div>
                    <div>
                      <div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-1.5">Sharpe Ratio</div>
                      <div className="text-2xl font-bold font-mono text-slate-200">
                        {scenario.sharpe_ratio?.toFixed(2) || "—"}
                      </div>
                    </div>
                    <div>
                      <div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-1.5">Gas Fees</div>
                      <div className="text-2xl font-bold font-mono text-error">
                        {formatCurrency(scenario.total_gas_fees)}
                      </div>
                    </div>
                    <div>
                      <div className="text-xs font-medium text-slate-400 uppercase tracking-wider mb-1.5">Trading Fees</div>
                      <div className="text-2xl font-bold font-mono text-error">
                        {formatCurrency(scenario.total_trading_fees)}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </>
          ) : (
            <div className="card bg-slate-900/20 border-dashed">
              <div className="card-body h-96 flex flex-col items-center justify-center text-slate-400">
                <Target className="w-16 h-16 mb-4 opacity-20" />
                <p className="text-lg font-medium">Select a scenario to view details</p>
                <p className="text-sm text-slate-500">Choose from the list on the left</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
