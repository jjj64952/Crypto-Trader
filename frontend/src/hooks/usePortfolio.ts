"use client";

import { useQuery } from "@tanstack/react-query";
import { portfolioApi } from "@/lib/api";

export function usePortfolioMetrics(scenarioId: number) {
  return useQuery({
    queryKey: ["portfolio", "metrics", scenarioId],
    queryFn: () => portfolioApi.getMetrics(scenarioId),
    enabled: !!scenarioId,
    refetchInterval: 5000,
  });
}

export function usePerformance(scenarioId: number) {
  return useQuery({
    queryKey: ["portfolio", "performance", scenarioId],
    queryFn: () => portfolioApi.getPerformance(scenarioId),
    enabled: !!scenarioId,
    refetchInterval: 10000,
  });
}

export function useCompareScenarios(scenarioIds: number[]) {
  return useQuery({
    queryKey: ["portfolio", "compare", scenarioIds],
    queryFn: () => portfolioApi.compare(scenarioIds),
    enabled: scenarioIds.length > 0,
    refetchInterval: 10000,
  });
}

export function useTrades(scenarioId?: number, page = 1, pageSize = 50) {
  return useQuery({
    queryKey: ["portfolio", "trades", { scenarioId, page, pageSize }],
    queryFn: () => portfolioApi.getTrades(scenarioId, page, pageSize),
    refetchInterval: 5000,
  });
}



