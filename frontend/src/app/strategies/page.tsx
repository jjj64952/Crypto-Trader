"use client";

import { useState } from "react";
import { Navigation } from "@/components/Navigation";
import { StrategyForm } from "@/components/StrategyForm";
import { useStrategies, useDeleteStrategy } from "@/hooks/useStrategies";
import { formatDate, cn } from "@/lib/utils";
import {
  Plus,
  Trash2,
  TrendingUp,
  Activity,
  BarChart3,
  Zap,
  ChevronRight,
} from "lucide-react";

const STRATEGY_ICONS: Record<string, typeof TrendingUp> = {
  ma_crossover: TrendingUp,
  momentum: Activity,
  rsi: BarChart3,
  breakout: Zap,
};

export default function StrategiesPage() {
  const [showForm, setShowForm] = useState(false);
  const { data: strategies, isLoading } = useStrategies();
  const deleteStrategy = useDeleteStrategy();

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-slate-100">Strategies</h1>
          <p className="text-slate-400 mt-1 text-lg">
            Create and manage your trading strategies
          </p>
        </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className={cn(
            "btn-primary flex items-center gap-2",
            showForm && "bg-error/10 text-error border-error/20 hover:bg-error/20"
          )}
        >
          {showForm ? (
            <>Cancel</>
          ) : (
            <>
              <Plus className="w-4 h-4" />
              New Strategy
            </>
          )}
        </button>
      </div>

      {/* Create Form */}
      {showForm && (
        <div className="card">
          <div className="card-header">
            <h2 className="font-semibold text-slate-100">Create New Strategy</h2>
          </div>
          <div className="card-body">
            <StrategyForm
              onSuccess={() => setShowForm(false)}
            />
          </div>
        </div>
      )}

      {/* Strategies List */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {isLoading ? (
          [...Array(3)].map((_, i) => (
            <div key={i} className="card animate-pulse">
              <div className="card-body">
                <div className="h-6 bg-slate-800 rounded w-3/4 mb-4" />
                <div className="h-4 bg-slate-800 rounded w-full mb-2" />
                <div className="h-4 bg-slate-800 rounded w-2/3" />
              </div>
            </div>
          ))
        ) : strategies?.length === 0 ? (
          <div className="col-span-full text-center py-12 bg-slate-900/20 rounded-xl border border-dashed border-slate-800">
            <TrendingUp className="w-16 h-16 mx-auto text-slate-700 mb-4" />
            <h3 className="text-xl font-medium mb-2 text-slate-300">No strategies yet</h3>
            <p className="text-slate-400 mb-6">
              Create your first strategy to start paper trading
            </p>
            <button
              onClick={() => setShowForm(true)}
              className="btn-primary inline-flex items-center gap-2"
            >
              <Plus className="w-4 h-4" />
              Create Strategy
            </button>
          </div>
        ) : (
          strategies?.map((strategy) => {
            const Icon = STRATEGY_ICONS[strategy.strategy_type] || TrendingUp;

            return (
              <div
                key={strategy.id}
                className={cn(
                  "card hover:border-slate-600 transition-all duration-300 group",
                  !strategy.is_active && "opacity-60"
                )}
              >
                <div className="card-body">
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 rounded-lg bg-primary/10 flex items-center justify-center text-primary shadow-sm">
                        <Icon className="w-5 h-5" />
                      </div>
                      <div>
                        <h3 className="font-semibold text-slate-100">{strategy.name}</h3>
                        <span className="text-xs text-slate-400 capitalize font-medium">
                          {strategy.strategy_type.replace("_", " ")}
                        </span>
                      </div>
                    </div>
                    <button
                      onClick={() => deleteStrategy.mutate(strategy.id)}
                      className="opacity-0 group-hover:opacity-100 p-2 rounded-lg hover:bg-error/10 text-error transition-all"
                      title="Delete Strategy"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>

                  {strategy.description && (
                    <p className="text-sm text-slate-400 mb-5 line-clamp-2">
                      {strategy.description}
                    </p>
                  )}

                  {/* Parameters */}
                  <div className="space-y-2 mb-5 p-3 bg-slate-900/50 rounded-lg border border-slate-800/50">
                    {Object.entries(strategy.parameters).map(([key, value]) => (
                      <div
                        key={key}
                        className="flex justify-between text-xs"
                      >
                        <span className="text-slate-500 capitalize font-medium">
                          {key.replace(/_/g, " ")}
                        </span>
                        <span className="font-mono text-slate-300">
                          {typeof value === "number"
                            ? value < 1 && value > -1 && value !== 0
                              ? value.toFixed(3)
                              : value
                            : value}
                        </span>
                      </div>
                    ))}
                  </div>

                  <div className="pt-4 border-t border-slate-800 flex items-center justify-between text-xs">
                    <span className="text-slate-500">
                      Created {formatDate(strategy.created_at)}
                    </span>
                    <ChevronRight className="w-4 h-4 text-slate-600 group-hover:text-primary transition-colors" />
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
