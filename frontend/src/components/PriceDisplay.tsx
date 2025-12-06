"use client";

import { useCurrentPrice } from "@/hooks/usePrice";
import { formatPrice, formatDate } from "@/lib/utils";
import { Activity } from "lucide-react";

export function PriceDisplay() {
  const { data: price, isLoading, error } = useCurrentPrice();

  if (isLoading) {
    return (
      <div className="card animate-pulse">
        <div className="card-body">
          <div className="h-8 bg-slate-800 rounded w-32 mb-2" />
          <div className="h-12 bg-slate-800 rounded w-48" />
        </div>
      </div>
    );
  }

  if (error || !price) {
    return (
      <div className="card border-error/30">
        <div className="card-body text-center">
          <p className="text-error">Failed to load price</p>
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="card-header">
        <div className="flex items-center gap-2">
          <Activity className="w-5 h-5 text-primary" />
          <span className="font-medium text-slate-200">{price.symbol}</span>
        </div>
        <span className="text-xs text-slate-400">
          via {price.source}
        </span>
      </div>
      <div className="card-body">
        <div className="flex items-baseline gap-3">
          <span className="text-4xl font-bold font-mono tracking-tight text-success">
            ${formatPrice(price.price)}
          </span>
        </div>
        <p className="text-xs text-slate-400 mt-2">
          Last updated: {formatDate(price.timestamp)}
        </p>
      </div>
    </div>
  );
}

export function PriceTickerCompact() {
  const { data: price } = useCurrentPrice();

  if (!price) return null;

  return (
    <div className="flex items-center gap-2 px-3 py-1.5 bg-slate-800/50 rounded-md border border-slate-700">
      <span className="text-sm text-slate-400">{price.symbol}</span>
      <span className="font-mono font-semibold text-success">
        ${formatPrice(price.price)}
      </span>
      <div className="w-2 h-2 rounded-full bg-success animate-pulse shadow-[0_0_8px_rgba(16,185,129,0.5)]" />
    </div>
  );
}
