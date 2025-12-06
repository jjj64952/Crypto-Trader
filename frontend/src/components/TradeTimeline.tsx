"use client";

import { useTrades } from "@/hooks/usePortfolio";
import { formatCurrency, formatPercent, formatDate, getPnLColor, cn } from "@/lib/utils";
import { ArrowUpRight, ArrowDownRight, Clock, DollarSign } from "lucide-react";

interface TradeTimelineProps {
  scenarioId?: number;
}

export function TradeTimeline({ scenarioId }: TradeTimelineProps) {
  const { data, isLoading } = useTrades(scenarioId, 1, 20);

  if (isLoading) {
    return (
      <div className="space-y-3">
        {[1, 2, 3].map((i) => (
          <div key={i} className="animate-pulse">
            <div className="h-20 bg-slate-800 rounded-lg" />
          </div>
        ))}
      </div>
    );
  }

  if (!data || data.trades.length === 0) {
    return (
      <div className="text-center py-12 text-slate-400 bg-slate-900/20 rounded-xl border border-dashed border-slate-800">
        <p>No trades recorded yet</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {data.trades.map((trade) => (
        <div
          key={trade.id}
          className={cn(
            "p-4 rounded-lg border transition-all hover:bg-slate-800/50 bg-slate-900/40 backdrop-blur-sm",
            trade.pnl >= 0
              ? "border-success/20"
              : "border-error/20"
          )}
        >
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-4">
              <div
                className={cn(
                  "w-10 h-10 rounded-full flex items-center justify-center shadow-sm",
                  trade.side === "long"
                    ? "bg-success/10 text-success"
                    : "bg-error/10 text-error"
                )}
              >
                {trade.side === "long" ? (
                  <ArrowUpRight className="w-5 h-5" />
                ) : (
                  <ArrowDownRight className="w-5 h-5" />
                )}
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <span className={cn("font-semibold text-sm uppercase tracking-wide", 
                    trade.side === "long" ? "text-success" : "text-error"
                  )}>
                    {trade.side}
                  </span>
                  <span className="text-xs px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 font-mono border border-slate-700">
                    {trade.leverage}x
                  </span>
                  <span
                    className={cn(
                      "text-xs px-1.5 py-0.5 rounded capitalize font-medium",
                      trade.status === "closed"
                        ? "bg-slate-800 text-slate-300"
                        : trade.status === "liquidated"
                        ? "bg-error/10 text-error"
                        : "bg-primary/10 text-primary"
                    )}
                  >
                    {trade.status}
                  </span>
                </div>
                <div className="flex items-center gap-4 mt-1.5 text-xs text-slate-400">
                  <span className="flex items-center gap-1">
                    <DollarSign className="w-3 h-3 text-slate-500" />
                    {formatCurrency(trade.size_usd)} size
                  </span>
                  <span>
                    Entry: <span className="text-slate-300 font-mono">${trade.entry_price.toFixed(4)}</span>
                  </span>
                  {trade.exit_price && (
                    <span>
                      Exit: <span className="text-slate-300 font-mono">${trade.exit_price.toFixed(4)}</span>
                    </span>
                  )}
                </div>
              </div>
            </div>

            <div className="text-right">
              <div className={cn("font-mono font-bold text-sm", 
                trade.pnl >= 0 ? "text-success" : "text-error"
              )}>
                {trade.pnl >= 0 ? "+" : ""}{formatCurrency(trade.pnl)}
              </div>
              <div className={cn("text-xs font-mono mt-0.5", 
                trade.pnl >= 0 ? "text-success" : "text-error"
              )}>
                {trade.pnl >= 0 ? "+" : ""}{formatPercent(trade.pnl_percent)}
              </div>
              <div className="flex items-center gap-1 text-[10px] text-slate-500 mt-1 justify-end">
                <Clock className="w-3 h-3" />
                {formatDate(trade.opened_at)}
              </div>
            </div>
          </div>

          {/* Fee breakdown */}
          <div className="mt-3 pt-3 border-t border-slate-800/50 flex gap-4 text-xs text-slate-500">
            <span>Fees: <span className="text-slate-400">{formatCurrency(trade.fees)}</span></span>
            {trade.closed_at && (
              <span>Duration: <span className="text-slate-400">{getTradesDuration(trade.opened_at, trade.closed_at)}</span></span>
            )}
          </div>
        </div>
      ))}

      {data.total_count > data.trades.length && (
        <div className="text-center py-3 border-t border-slate-800 mt-4">
          <span className="text-xs text-slate-500">
            Showing {data.trades.length} of {data.total_count} trades
          </span>
        </div>
      )}
    </div>
  );
}

function getTradesDuration(start: string, end: string): string {
  const diff = new Date(end).getTime() - new Date(start).getTime();
  const minutes = Math.floor(diff / 60000);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);

  if (days > 0) return `${days}d ${hours % 24}h`;
  if (hours > 0) return `${hours}h ${minutes % 60}m`;
  return `${minutes}m`;
}
