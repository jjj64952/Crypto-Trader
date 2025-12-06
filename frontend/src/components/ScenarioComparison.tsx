"use client";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { PerformanceSummary } from "@/lib/api";
import { formatCurrency, formatDateShort, formatPercent, cn } from "@/lib/utils";

interface ScenarioComparisonProps {
  scenarios: PerformanceSummary[];
}

// Professional qualitative color palette
const COLORS = [
  "#3b82f6", // Primary Blue
  "#10b981", // Success Green
  "#8b5cf6", // Purple
  "#f59e0b", // Amber
  "#ef4444", // Red
  "#ec4899", // Pink
  "#06b6d4", // Cyan
];

export function ScenarioComparison({ scenarios }: ScenarioComparisonProps) {
  if (!scenarios || scenarios.length === 0) {
    return (
      <div className="h-80 flex items-center justify-center text-slate-400 border border-dashed border-slate-800 rounded-xl bg-slate-900/20">
        <p>Select scenarios to compare</p>
      </div>
    );
  }

  // Merge all equity curves into a single dataset
  const mergedData: Record<string, any>[] = [];
  const timeMap = new Map<number, Record<string, any>>();

  scenarios.forEach((scenario, idx) => {
    scenario.equity_curve.forEach((point) => {
      const time = new Date(point.timestamp).getTime();
      if (!timeMap.has(time)) {
        timeMap.set(time, {
          time,
          formattedTime: formatDateShort(point.timestamp),
        });
      }
      const entry = timeMap.get(time)!;
      entry[`equity_${scenario.scenario_id}`] = point.equity;
      entry[`name_${scenario.scenario_id}`] = `${scenario.scenario_name} (${scenario.leverage}x)`;
    });
  });

  // Sort by time
  const sortedData = Array.from(timeMap.values()).sort((a, b) => a.time - b.time);

  return (
    <div className="space-y-6">
      <div className="h-[400px] w-full p-4 rounded-xl bg-slate-900/40 border border-slate-800 backdrop-blur-sm">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={sortedData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
            <XAxis
              dataKey="formattedTime"
              tick={{ fill: "#94a3b8", fontSize: 11 }}
              axisLine={{ stroke: "#334155" }}
              tickLine={{ stroke: "#334155" }}
              minTickGap={30}
            />
            <YAxis
              tick={{ fill: "#94a3b8", fontSize: 11 }}
              axisLine={{ stroke: "#334155" }}
              tickLine={{ stroke: "#334155" }}
              tickFormatter={(value) => `$${value.toLocaleString()}`}
              width={60}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1e293b",
                borderColor: "#334155",
                borderRadius: "8px",
                padding: "12px",
                boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)",
                color: "#f1f5f9",
              }}
              itemStyle={{ padding: 0 }}
              labelStyle={{ color: "#94a3b8", marginBottom: "8px" }}
              formatter={(value: number, name: string) => {
                const scenarioId = name.replace("equity_", "");
                const scenario = scenarios.find((s) => s.scenario_id === parseInt(scenarioId));
                return [
                  formatCurrency(value),
                  scenario ? `${scenario.scenario_name} (${scenario.leverage}x)` : name,
                ];
              }}
            />
            <Legend
              wrapperStyle={{ paddingTop: "20px" }}
              formatter={(value) => {
                const scenarioId = value.replace("equity_", "");
                const scenario = scenarios.find((s) => s.scenario_id === parseInt(scenarioId));
                return (
                  <span className="text-slate-300 text-xs font-medium ml-1">
                    {scenario ? `${scenario.scenario_name} (${scenario.leverage}x)` : value}
                  </span>
                );
              }}
            />
            {scenarios.map((scenario, idx) => (
              <Line
                key={scenario.scenario_id}
                type="monotone"
                dataKey={`equity_${scenario.scenario_id}`}
                stroke={COLORS[idx % COLORS.length]}
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 6, strokeWidth: 0 }}
                name={`equity_${scenario.scenario_id}`}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Comparison Table */}
      <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900/40 backdrop-blur-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-900/60">
                <th className="text-left py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Scenario</th>
                <th className="text-right py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Leverage</th>
                <th className="text-right py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Current Equity</th>
                <th className="text-right py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">PnL</th>
                <th className="text-right py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Win Rate</th>
                <th className="text-right py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Max DD</th>
                <th className="text-right py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">Sharpe</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {scenarios.map((scenario, idx) => (
                <tr
                  key={scenario.scenario_id}
                  className="hover:bg-slate-800/50 transition-colors"
                >
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-3">
                      <div
                        className="w-2.5 h-2.5 rounded-full shadow-[0_0_8px_rgba(0,0,0,0.3)]"
                        style={{ backgroundColor: COLORS[idx % COLORS.length] }}
                      />
                      <span className="font-medium text-slate-200">{scenario.scenario_name}</span>
                    </div>
                  </td>
                  <td className="text-right py-3 px-4 font-mono text-slate-400">{scenario.leverage}x</td>
                  <td className="text-right py-3 px-4 font-mono text-slate-200">
                    {formatCurrency(scenario.metrics.current_equity)}
                  </td>
                  <td
                    className={cn(
                      "text-right py-3 px-4 font-mono font-medium",
                      scenario.metrics.total_pnl >= 0 ? "text-success" : "text-error"
                    )}
                  >
                    {formatPercent(scenario.metrics.total_pnl_percent)}
                  </td>
                  <td className="text-right py-3 px-4 font-mono text-slate-300">
                    {scenario.metrics.win_rate.toFixed(1)}%
                  </td>
                  <td className="text-right py-3 px-4 font-mono text-error">
                    {formatPercent(-scenario.metrics.max_drawdown_percent)}
                  </td>
                  <td className="text-right py-3 px-4 font-mono text-slate-300">
                    {scenario.metrics.sharpe_ratio?.toFixed(2) || "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
