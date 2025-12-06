"use client";

import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from "recharts";
import { EquityPoint } from "@/lib/api";
import { formatCurrency, formatDateShort } from "@/lib/utils";

interface EquityChartProps {
  data: EquityPoint[];
  initialCapital: number;
}

export function EquityChart({ data, initialCapital }: EquityChartProps) {
  if (!data || data.length === 0) {
    return (
      <div className="h-64 flex items-center justify-center text-slate-400 bg-slate-900/20 rounded-lg border border-dashed border-slate-800">
        <p>No equity data available yet</p>
      </div>
    );
  }

  const chartData = data.map((point) => ({
    ...point,
    time: new Date(point.timestamp).getTime(),
    formattedTime: formatDateShort(point.timestamp),
  }));

  const latestEquity = chartData[chartData.length - 1]?.equity || initialCapital;
  const isProfit = latestEquity >= initialCapital;
  const gradientColor = isProfit ? "#10b981" : "#ef4444";

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="equityGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor={gradientColor} stopOpacity={0.3} />
              <stop offset="95%" stopColor={gradientColor} stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
          <XAxis
            dataKey="formattedTime"
            tick={{ fill: "#94a3b8", fontSize: 11 }}
            axisLine={{ stroke: "#334155" }}
            tickLine={{ stroke: "#334155" }}
          />
          <YAxis
            tick={{ fill: "#94a3b8", fontSize: 11 }}
            axisLine={{ stroke: "#334155" }}
            tickLine={{ stroke: "#334155" }}
            tickFormatter={(value) => `$${value.toFixed(0)}`}
            domain={["auto", "auto"]}
            width={60}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#1e293b",
              borderColor: "#334155",
              borderRadius: "8px",
              padding: "8px 12px",
              boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
              color: "#f1f5f9",
            }}
            itemStyle={{ padding: 0 }}
            labelStyle={{ color: "#94a3b8", marginBottom: "4px" }}
            formatter={(value: number) => [formatCurrency(value), "Equity"]}
          />
          <ReferenceLine
            y={initialCapital}
            stroke="#64748b"
            strokeDasharray="5 5"
            label={{
              value: "Initial",
              fill: "#64748b",
              fontSize: 10,
              position: "insideRight",
            }}
          />
          <Area
            type="monotone"
            dataKey="equity"
            stroke={gradientColor}
            strokeWidth={2}
            fill="url(#equityGradient)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
