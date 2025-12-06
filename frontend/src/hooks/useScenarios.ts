"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { scenariosApi, ScenarioCreate } from "@/lib/api";

export function useScenarios(strategyId?: number) {
  return useQuery({
    queryKey: ["scenarios", { strategyId }],
    queryFn: () => scenariosApi.list(strategyId),
  });
}

export function useScenario(id: number) {
  return useQuery({
    queryKey: ["scenarios", id],
    queryFn: () => scenariosApi.get(id),
    enabled: !!id,
    refetchInterval: 5000, // Refresh every 5 seconds for running scenarios
  });
}

export function useCreateScenario() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: ScenarioCreate) => scenariosApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["scenarios"] });
    },
  });
}

export function useStartScenario() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => scenariosApi.start(id),
    onSuccess: (_, id) => {
      queryClient.invalidateQueries({ queryKey: ["scenarios"] });
      queryClient.invalidateQueries({ queryKey: ["scenarios", id] });
    },
  });
}

export function useStopScenario() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => scenariosApi.stop(id),
    onSuccess: (_, id) => {
      queryClient.invalidateQueries({ queryKey: ["scenarios"] });
      queryClient.invalidateQueries({ queryKey: ["scenarios", id] });
    },
  });
}

export function useCloneWithLeverage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      strategyId,
      namePrefix,
      leverageValues,
    }: {
      strategyId: number;
      namePrefix: string;
      leverageValues: number[];
    }) => scenariosApi.cloneWithLeverage(strategyId, namePrefix, leverageValues),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["scenarios"] });
    },
  });
}

export function useDeleteScenario() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => scenariosApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["scenarios"] });
    },
  });
}



