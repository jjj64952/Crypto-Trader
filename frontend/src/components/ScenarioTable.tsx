"use client";

import { useScenarios, useStartScenario, useStopScenario } from "@/hooks/useScenarios";
import { formatCurrency, formatPercent, cn } from "@/lib/utils";
import { Play, Square, TrendingUp, TrendingDown } from "lucide-react";

interface ScenarioTableProps {
  strategyId?: number;
  onSelect?: (scenarioId: number) => void;
  selectedIds?: number[];
}

export function ScenarioTable({ strategyId, onSelect, selectedIds = [] }: ScenarioTableProps) {
  const { data: scenarios, isLoading } = useScenarios(strategyId);
  const startScenario = useStartScenario();
  const stopScenario = useStopScenario();

  if (isLoading) {
    return (
      <div className="space-y-2">
        {[1, 2, 3].map((i) => (
          <div key={i} className="animate-pulse h-16 bg-slate-800 rounded-lg" />
        ))}
      </div>
    );
  }

  if (!scenarios || scenarios.length === 0) {
    return (
      <div className="text-center py-12 text-slate-400 border border-dashed border-slate-800 rounded-xl bg-slate-900/20">
        <p>No scenarios created yet</p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900/40 backdrop-blur-sm">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-slate-800 bg-slate-900/60">
              {onSelect && (
                <th className="py-3 px-4 w-8"></th>
              )}
              <th className="py-3 px-4 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Scenario</th>
              <th className="py-3 px-4 text-right text-xs font-semibold text-slate-400 uppercase tracking-wider">Leverage</th>
              <th className="py-3 px-4 text-right text-xs font-semibold text-slate-400 uppercase tracking-wider">Equity</th>
              <th className="py-3 px-4 text-right text-xs font-semibold text-slate-400 uppercase tracking-wider">PnL</th>
              <th className="py-3 px-4 text-center text-xs font-semibold text-slate-400 uppercase tracking-wider">Status</th>
              <th className="py-3 px-4 text-right text-xs font-semibold text-slate-400 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {scenarios.map((scenario) => {
              const pnl = scenario.current_equity - scenario.initial_capital;
              const pnlPercent = (pnl / scenario.initial_capital) * 100;
              const isSelected = selectedIds.includes(scenario.id);

              return (
                <tr
                  key={scenario.id}
                  className={cn(
                    "transition-colors",
                    isSelected ? "bg-primary/5" : "hover:bg-slate-800/50",
                    onSelect && "cursor-pointer"
                  )}
                  onClick={() => onSelect?.(scenario.id)}
                >
                  {onSelect && (
                    <td className="py-3 px-4">
                      <input
                        type="checkbox"
                        checked={isSelected}
                        onChange={() => {}}
                        className="w-4 h-4 rounded border-slate-600 bg-slate-900 text-primary focus:ring-primary/50"
                      />
                    </td>
                  )}
                  <td className="py-3 px-4">
                    <div className="font-medium text-slate-200">{scenario.name}</div>
                    <div className="text-xs text-slate-500">
                      Initial: {formatCurrency(scenario.initial_capital)}
                    </div>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <span className="inline-flex items-center px-2 py-1 rounded bg-slate-800 font-mono text-xs text-slate-300 border border-slate-700">
                      {scenario.leverage}x
                    </span>
                  </td>
                  <td className="py-3 px-4 text-right font-mono text-slate-200">
                    {formatCurrency(scenario.current_equity)}
                  </td>
                  <td className="py-3 px-4 text-right">
                    <div className="flex items-center justify-end gap-2">
                      {pnl >= 0 ? (
                        <TrendingUp className="w-3.5 h-3.5 text-success" />
                      ) : (
                        <TrendingDown className="w-3.5 h-3.5 text-error" />
                      )}
                      <span className={cn("font-mono font-medium", pnl >= 0 ? "text-success" : "text-error")}>
                        {formatPercent(pnlPercent)}
                      </span>
                    </div>
                  </td>
                  <td className="py-3 px-4 text-center">
                    <span
                      className={cn(
                        "badge",
                        scenario.is_running ? "badge-success" : "badge-neutral"
                      )}
                    >
                      {scenario.is_running ? (
                        <>
                          <span className="w-1.5 h-1.5 rounded-full bg-success animate-pulse mr-1.5" />
                          Running
                        </>
                      ) : (
                        "Stopped"
                      )}
                    </span>
                  </td>
                  <td className="py-3 px-4">
                    <div className="flex items-center justify-end gap-2" onClick={(e) => e.stopPropagation()}>
                      {scenario.is_running ? (
                        <button
                          onClick={() => stopScenario.mutate(scenario.id)}
                          disabled={stopScenario.isPending}
                          className="btn-danger p-1.5 rounded-md h-8 w-8 flex items-center justify-center"
                          title="Stop"
                        >
                          <Square className="w-4 h-4 fill-current" />
                        </button>
                      ) : (
                        <button
                          onClick={() => startScenario.mutate(scenario.id)}
                          disabled={startScenario.isPending}
                          className="btn-primary p-1.5 rounded-md h-8 w-8 flex items-center justify-center bg-success hover:bg-success-hover border-transparent"
                          title="Start"
                        >
                          <Play className="w-4 h-4 fill-current" />
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
