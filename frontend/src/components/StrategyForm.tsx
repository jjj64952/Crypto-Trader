"use client";

import { useState } from "react";
import { useCreateStrategy } from "@/hooks/useStrategies";
import { useCloneWithLeverage } from "@/hooks/useScenarios";
import { cn } from "@/lib/utils";
import { Plus, TrendingUp, Activity, BarChart3, Zap } from "lucide-react";

const STRATEGY_TYPES = [
  {
    id: "ma_crossover",
    name: "MA Crossover",
    icon: TrendingUp,
    description: "Trade on moving average crossovers",
    defaultParams: { fast_period: 10, slow_period: 20, signal_threshold: 0 },
  },
  {
    id: "momentum",
    name: "Momentum",
    icon: Activity,
    description: "Trade on price momentum",
    defaultParams: { lookback_period: 14, upper_threshold: 0.02, lower_threshold: -0.02 },
  },
  {
    id: "rsi",
    name: "RSI",
    icon: BarChart3,
    description: "Trade on RSI overbought/oversold",
    defaultParams: { period: 14, overbought: 70, oversold: 30 },
  },
  {
    id: "breakout",
    name: "Breakout",
    icon: Zap,
    description: "Trade on price breakouts",
    defaultParams: { lookback_period: 20, breakout_threshold: 0.01 },
  },
];

const DEFAULT_LEVERAGE_VALUES = [1, 2, 5, 10, 20];

interface StrategyFormProps {
  onSuccess?: () => void;
}

export function StrategyForm({ onSuccess }: StrategyFormProps) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [selectedType, setSelectedType] = useState(STRATEGY_TYPES[0]);
  const [params, setParams] = useState(STRATEGY_TYPES[0].defaultParams);
  const [leverageValues, setLeverageValues] = useState([1, 2, 5]);
  const [initialCapital, setInitialCapital] = useState(1000);

  const createStrategy = useCreateStrategy();
  const cloneWithLeverage = useCloneWithLeverage();

  const handleTypeChange = (type: typeof STRATEGY_TYPES[0]) => {
    setSelectedType(type);
    setParams(type.defaultParams);
  };

  const handleParamChange = (key: string, value: string) => {
    const numValue = parseFloat(value);
    if (!isNaN(numValue)) {
      setParams((prev) => ({ ...prev, [key]: numValue }));
    }
  };

  const toggleLeverage = (lev: number) => {
    setLeverageValues((prev) =>
      prev.includes(lev) ? prev.filter((l) => l !== lev) : [...prev, lev].sort((a, b) => a - b)
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;

    try {
      // Create strategy
      const strategy = await createStrategy.mutateAsync({
        name: name.trim(),
        description: description.trim() || undefined,
        strategy_type: selectedType.id,
        parameters: params,
      });

      // Create scenarios with different leverage values
      if (leverageValues.length > 0) {
        await cloneWithLeverage.mutateAsync({
          strategyId: strategy.id,
          namePrefix: name.trim(),
          leverageValues,
        });
      }

      // Reset form
      setName("");
      setDescription("");
      setParams(selectedType.defaultParams);
      onSuccess?.();
    } catch (error) {
      console.error("Failed to create strategy:", error);
    }
  };

  const isLoading = createStrategy.isPending || cloneWithLeverage.isPending;

  return (
    <form onSubmit={handleSubmit} className="space-y-8 p-1">
      {/* Strategy Name */}
      <div className="space-y-4">
        <div className="input-group">
          <label className="label">Strategy Name</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="My XRP Strategy"
            className="input"
            required
          />
        </div>

        {/* Description */}
        <div className="input-group">
          <label className="label">Description (optional)</label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Describe your strategy..."
            className="input min-h-[80px] resize-none"
            rows={3}
          />
        </div>
      </div>

      <div className="border-t border-slate-800 my-6" />

      {/* Strategy Type */}
      <div className="space-y-4">
        <label className="label">Strategy Type</label>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {STRATEGY_TYPES.map((type) => (
            <button
              key={type.id}
              type="button"
              onClick={() => handleTypeChange(type)}
              className={cn(
                "p-4 rounded-xl border text-left transition-all duration-200 flex flex-col gap-2",
                selectedType.id === type.id
                  ? "border-primary bg-primary/10 shadow-lg shadow-primary/10"
                  : "border-slate-800 bg-slate-900/50 hover:border-slate-600 hover:bg-slate-800"
              )}
            >
              <div className="flex items-center gap-2">
                <type.icon
                  className={cn(
                    "w-5 h-5",
                    selectedType.id === type.id ? "text-primary" : "text-slate-500"
                  )}
                />
                <span className={cn("font-medium", selectedType.id === type.id ? "text-slate-100" : "text-slate-300")}>
                  {type.name}
                </span>
              </div>
              <p className="text-xs text-slate-400 leading-relaxed">{type.description}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Strategy Parameters */}
      <div className="space-y-4">
        <label className="label">Parameters</label>
        <div className="grid grid-cols-2 gap-4 p-4 rounded-xl bg-slate-900/30 border border-slate-800/50">
          {Object.entries(params).map(([key, value]) => (
            <div key={key} className="input-group">
              <label className="text-xs text-slate-400 font-medium capitalize block mb-1.5">
                {key.replace(/_/g, " ")}
              </label>
              <input
                type="number"
                value={value}
                onChange={(e) => handleParamChange(key, e.target.value)}
                step={key.includes("threshold") ? 0.001 : 1}
                className="input bg-slate-950"
              />
            </div>
          ))}
        </div>
      </div>

      {/* Initial Capital */}
      <div className="input-group">
        <label className="label">Initial Capital (USD)</label>
        <input
          type="number"
          value={initialCapital}
          onChange={(e) => setInitialCapital(parseFloat(e.target.value) || 1000)}
          min={100}
          step={100}
          className="input"
        />
      </div>

      <div className="border-t border-slate-800 my-6" />

      {/* Leverage Scenarios */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <label className="label">Leverage Scenarios</label>
          {leverageValues.length > 0 && (
            <span className="text-xs text-slate-500 font-mono">
              {leverageValues.length} scenarios selected
            </span>
          )}
        </div>
        <div className="flex flex-wrap gap-2">
          {DEFAULT_LEVERAGE_VALUES.map((lev) => (
            <button
              key={lev}
              type="button"
              onClick={() => toggleLeverage(lev)}
              className={cn(
                "px-4 py-2 rounded-lg border font-mono text-sm transition-all duration-200",
                leverageValues.includes(lev)
                  ? "border-primary bg-primary/10 text-primary shadow-sm"
                  : "border-slate-800 bg-slate-900/50 text-slate-400 hover:border-slate-600 hover:text-slate-200"
              )}
            >
              {lev}x
            </button>
          ))}
        </div>
      </div>

      {/* Submit */}
      <button
        type="submit"
        disabled={isLoading || !name.trim() || leverageValues.length === 0}
        className="btn-primary w-full flex items-center justify-center gap-2 py-3.5 mt-8"
      >
        {isLoading ? (
          <>
            <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            <span>Creating...</span>
          </>
        ) : (
          <>
            <Plus className="w-4 h-4" />
            <span>Create Strategy & Scenarios</span>
          </>
        )}
      </button>
    </form>
  );
}
