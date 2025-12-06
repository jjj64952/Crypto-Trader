"use client";

import { useState } from "react";
import { PriceDisplay } from "@/components/PriceDisplay";
import { ScenarioComparison } from "@/components/ScenarioComparison";
import { TradeTimeline } from "@/components/TradeTimeline";
import { ScenarioTable } from "@/components/ScenarioTable";
import { MetricsCard, MetricsGrid } from "@/components/MetricsCard";
import { useCompareScenarios } from "@/hooks/usePortfolio";
import { useScenarios } from "@/hooks/useScenarios";
import { useCurrentPrice } from "@/hooks/usePrice";
import { formatCurrency, formatPercent, formatPrice } from "@/lib/utils";
import {
  DollarSign,
  TrendingUp,
  TrendingDown,
  Activity,
  Percent,
  Fuel,
  BarChart3,
} from "lucide-react";

export default function DashboardPage() {
  const [selectedScenarioIds, setSelectedScenarioIds] = useState<number[]>([]);
  const { data: scenarios } = useScenarios();
  const { data: comparisons } = useCompareScenarios(selectedScenarioIds);
  const { data: currentPrice } = useCurrentPrice();

  const handleScenarioSelect = (id: number) => {
    setSelectedScenarioIds((prev) =>
      prev.includes(id) ? prev.filter((s) => s !== id) : [...prev, id]
    );
  };

  // Aggregate metrics from all scenarios
  const totalEquity = scenarios?.reduce((sum, s) => sum + s.current_equity, 0) || 0;
  const totalInitial = scenarios?.reduce((sum, s) => sum + s.initial_capital, 0) || 0;
  const totalPnL = totalEquity - totalInitial;
  const totalPnLPercent = totalInitial > 0 ? (totalPnL / totalInitial) * 100 : 0;
  const runningCount = scenarios?.filter((s) => s.is_running).length || 0;

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-slate-100">Dashboard</h1>
          <p className="text-slate-400 mt-1 text-lg">
            GMX Paper Trading Simulator - XRP/USD Perpetuals
          </p>
        </div>
      </div>

      {/* Metrics Overview */}
      <MetricsGrid>
        <MetricsCard
          title="Live Price"
          value={currentPrice ? `$${formatPrice(currentPrice.price)}` : "—"}
          subtitle={currentPrice?.source}
          icon={Activity}
          trend="neutral"
        />
        <MetricsCard
          title="Total Equity"
          value={formatCurrency(totalEquity)}
          subtitle={`Initial: ${formatCurrency(totalInitial)}`}
          icon={DollarSign}
          trend={totalPnL >= 0 ? "up" : "down"}
        />
        <MetricsCard
          title="Total PnL"
          value={formatPercent(totalPnLPercent)}
          subtitle={formatCurrency(totalPnL)}
          icon={totalPnL >= 0 ? TrendingUp : TrendingDown}
          trend={totalPnL >= 0 ? "up" : "down"}
        />
        <MetricsCard
          title="Active Scenarios"
          value={`${runningCount}/${scenarios?.length || 0}`}
          subtitle="Running / Total"
          icon={BarChart3}
          trend="neutral"
        />
      </MetricsGrid>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Price & Charts */}
        <div className="lg:col-span-2 space-y-6">
          {/* Price Display */}
          <PriceDisplay />

          {/* Scenario Comparison */}
          <div className="card">
            <div className="card-header">
              <div>
                <h2 className="text-lg font-semibold text-slate-100">Leverage Comparison</h2>
                <p className="text-sm text-slate-400 mt-1">
                  Select scenarios below to compare performance
                </p>
              </div>
            </div>
            <div className="card-body">
              {comparisons && comparisons.length > 0 ? (
                <ScenarioComparison scenarios={comparisons} />
              ) : (
                <div className="h-80 flex flex-col items-center justify-center text-slate-400 bg-slate-900/20 rounded-xl border border-dashed border-slate-800">
                  <BarChart3 className="w-12 h-12 mb-4 opacity-20" />
                  <p>Select scenarios to compare</p>
                </div>
              )}
            </div>
          </div>

          {/* Recent Trades */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-slate-100">Recent Trades</h2>
            </div>
            <div className="card-body">
              <TradeTimeline />
            </div>
          </div>
        </div>

        {/* Right Column - Scenarios */}
        <div className="space-y-6">
          {/* Scenarios List */}
          <div className="card">
            <div className="card-header">
              <div>
                <h2 className="text-lg font-semibold text-slate-100">Scenarios</h2>
                <p className="text-sm text-slate-400 mt-1">
                  Click checkboxes to compare
                </p>
              </div>
            </div>
            <div className="card-body p-0">
              <div className="p-4">
                <ScenarioTable
                  onSelect={handleScenarioSelect}
                  selectedIds={selectedScenarioIds}
                />
              </div>
            </div>
          </div>

          {/* Quick Stats */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-lg font-semibold text-slate-100">Fee Summary</h2>
            </div>
            <div className="card-body space-y-4">
              <div className="flex items-center justify-between p-3 rounded-lg bg-slate-900/50 border border-slate-800/50">
                <div className="flex items-center gap-3 text-slate-400">
                  <div className="p-2 rounded-md bg-slate-800 text-slate-300">
                    <Percent className="w-4 h-4" />
                  </div>
                  <span className="text-sm font-medium">Trading Fees</span>
                </div>
                <span className="font-mono text-error font-medium">
                  {formatCurrency(
                    comparisons?.reduce((sum, c) => sum + c.metrics.total_trading_fees, 0) || 0
                  )}
                </span>
              </div>
              
              <div className="flex items-center justify-between p-3 rounded-lg bg-slate-900/50 border border-slate-800/50">
                <div className="flex items-center gap-3 text-slate-400">
                  <div className="p-2 rounded-md bg-slate-800 text-slate-300">
                    <Fuel className="w-4 h-4" />
                  </div>
                  <span className="text-sm font-medium">Gas Fees</span>
                </div>
                <span className="font-mono text-error font-medium">
                  {formatCurrency(
                    comparisons?.reduce((sum, c) => sum + c.metrics.total_gas_fees, 0) || 0
                  )}
                </span>
              </div>

              <div className="pt-4 border-t border-slate-800 mt-2">
                <div className="flex items-center justify-between">
                  <span className="text-slate-300 font-medium">Total Fees</span>
                  <span className="font-mono text-lg font-bold text-error">
                    {formatCurrency(
                      comparisons?.reduce(
                        (sum, c) => sum + c.metrics.total_trading_fees + c.metrics.total_gas_fees,
                        0
                      ) || 0
                    )}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
