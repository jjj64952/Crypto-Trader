"use client";

import { useState } from "react";
import { Navigation } from "@/components/Navigation";
import { useTrades } from "@/hooks/usePortfolio";
import { useScenarios } from "@/hooks/useScenarios";
import { formatCurrency, formatPercent, formatDate, cn, getPnLColor } from "@/lib/utils";
import {
  ArrowUpRight,
  ArrowDownRight,
  ChevronLeft,
  ChevronRight,
  Filter,
} from "lucide-react";

export default function TradesPage() {
  const [page, setPage] = useState(1);
  const [selectedScenario, setSelectedScenario] = useState<number | undefined>();
  const { data: scenarios } = useScenarios();
  const { data: tradeLog, isLoading } = useTrades(selectedScenario, page, 25);

  const totalPages = tradeLog ? Math.ceil(tradeLog.total_count / tradeLog.page_size) : 1;

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-slate-100">Trade Log</h1>
          <p className="text-slate-400 mt-1 text-lg">
            Complete history of all paper trades
          </p>
        </div>

        {/* Filter */}
        <div className="flex items-center gap-3 bg-slate-900/50 p-2 rounded-lg border border-slate-800">
          <Filter className="w-4 h-4 text-slate-400 ml-2" />
          <select
            value={selectedScenario || ""}
            onChange={(e) => {
              setSelectedScenario(e.target.value ? parseInt(e.target.value) : undefined);
              setPage(1);
            }}
            className="bg-transparent text-slate-200 text-sm focus:outline-none border-none w-48"
          >
            <option value="" className="bg-slate-900">All Scenarios</option>
            {scenarios?.map((s) => (
              <option key={s.id} value={s.id} className="bg-slate-900">
                {s.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Trade Table */}
      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-slate-800 bg-slate-900/60">
                <th className="py-4 px-4 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Time</th>
                <th className="py-4 px-4 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Scenario</th>
                <th className="py-4 px-4 text-center text-xs font-semibold text-slate-400 uppercase tracking-wider">Side</th>
                <th className="py-4 px-4 text-right text-xs font-semibold text-slate-400 uppercase tracking-wider">Size</th>
                <th className="py-4 px-4 text-right text-xs font-semibold text-slate-400 uppercase tracking-wider">Entry</th>
                <th className="py-4 px-4 text-right text-xs font-semibold text-slate-400 uppercase tracking-wider">Exit</th>
                <th className="py-4 px-4 text-right text-xs font-semibold text-slate-400 uppercase tracking-wider">PnL</th>
                <th className="py-4 px-4 text-right text-xs font-semibold text-slate-400 uppercase tracking-wider">Fees</th>
                <th className="py-4 px-4 text-center text-xs font-semibold text-slate-400 uppercase tracking-wider">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {isLoading ? (
                [...Array(10)].map((_, i) => (
                  <tr key={i}>
                    <td colSpan={9} className="py-4 px-4">
                      <div className="animate-pulse h-8 bg-slate-800 rounded" />
                    </td>
                  </tr>
                ))
              ) : tradeLog?.trades.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-16 text-center text-slate-400">
                    No trades found
                  </td>
                </tr>
              ) : (
                tradeLog?.trades.map((trade) => (
                  <tr
                    key={trade.id}
                    className="hover:bg-slate-800/40 transition-colors"
                  >
                    <td className="py-4 px-4">
                      <div className="text-sm font-medium text-slate-200">{formatDate(trade.opened_at)}</div>
                      {trade.closed_at && (
                        <div className="text-xs text-slate-500 mt-0.5">
                          → {formatDate(trade.closed_at)}
                        </div>
                      )}
                    </td>
                    <td className="py-4 px-4">
                      <span className="text-sm font-medium text-slate-200">{trade.scenario_name}</span>
                      <span className="ml-2 text-xs text-slate-400 bg-slate-800 px-1.5 py-0.5 rounded border border-slate-700">
                        {trade.leverage}x
                      </span>
                    </td>
                    <td className="py-4 px-4 text-center">
                      <span
                        className={cn(
                          "inline-flex items-center gap-1 px-2 py-1 rounded text-xs font-bold uppercase tracking-wide",
                          trade.side === "long"
                            ? "bg-success/10 text-success border border-success/20"
                            : "bg-error/10 text-error border border-error/20"
                        )}
                      >
                        {trade.side === "long" ? (
                          <ArrowUpRight className="w-3 h-3" />
                        ) : (
                          <ArrowDownRight className="w-3 h-3" />
                        )}
                        {trade.side}
                      </span>
                    </td>
                    <td className="py-4 px-4 text-right font-mono text-slate-300">
                      {formatCurrency(trade.size_usd)}
                    </td>
                    <td className="py-4 px-4 text-right font-mono text-slate-300">
                      ${trade.entry_price.toFixed(4)}
                    </td>
                    <td className="py-4 px-4 text-right font-mono text-slate-300">
                      {trade.exit_price ? `$${trade.exit_price.toFixed(4)}` : "—"}
                    </td>
                    <td className="py-4 px-4 text-right">
                      <div className={cn("font-mono font-medium", getPnLColor(trade.pnl))}>
                        {formatCurrency(trade.pnl)}
                      </div>
                      <div className={cn("text-xs font-mono", getPnLColor(trade.pnl))}>
                        {formatPercent(trade.pnl_percent)}
                      </div>
                    </td>
                    <td className="py-4 px-4 text-right font-mono text-error">
                      {formatCurrency(trade.fees)}
                    </td>
                    <td className="py-4 px-4 text-center">
                      <span
                        className={cn(
                          "px-2 py-1 rounded text-xs font-medium capitalize",
                          trade.status === "closed"
                            ? "bg-slate-800 text-slate-300 border border-slate-700"
                            : trade.status === "liquidated"
                            ? "bg-error/10 text-error border border-error/20"
                            : "bg-primary/10 text-primary border border-primary/20"
                        )}
                      >
                        {trade.status}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {tradeLog && tradeLog.total_count > tradeLog.page_size && (
          <div className="border-t border-slate-800 px-4 py-4 flex items-center justify-between bg-slate-900/30">
            <div className="text-sm text-slate-400">
              Showing <span className="font-medium text-slate-200">{(page - 1) * tradeLog.page_size + 1}</span> -{" "}
              <span className="font-medium text-slate-200">{Math.min(page * tradeLog.page_size, tradeLog.total_count)}</span> of{" "}
              <span className="font-medium text-slate-200">{tradeLog.total_count}</span> results
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1}
                className="p-2 rounded-lg hover:bg-slate-800 disabled:opacity-50 disabled:cursor-not-allowed border border-transparent hover:border-slate-700 transition-all"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <span className="px-3 py-1 text-sm font-medium text-slate-300">
                Page {page} of {totalPages}
              </span>
              <button
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                disabled={page === totalPages}
                className="p-2 rounded-lg hover:bg-slate-800 disabled:opacity-50 disabled:cursor-not-allowed border border-transparent hover:border-slate-700 transition-all"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
