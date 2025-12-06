"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { strategiesApi, StrategyCreate, Strategy } from "@/lib/api";

export function useStrategies(activeOnly = false) {
  return useQuery({
    queryKey: ["strategies", { activeOnly }],
    queryFn: () => strategiesApi.list(activeOnly),
  });
}

export function useStrategy(id: number) {
  return useQuery({
    queryKey: ["strategies", id],
    queryFn: () => strategiesApi.get(id),
    enabled: !!id,
  });
}

export function useCreateStrategy() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: StrategyCreate) => strategiesApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["strategies"] });
    },
  });
}

export function useUpdateStrategy() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<StrategyCreate> }) =>
      strategiesApi.update(id, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ["strategies"] });
      queryClient.invalidateQueries({ queryKey: ["strategies", variables.id] });
    },
  });
}

export function useDeleteStrategy() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => strategiesApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["strategies"] });
    },
  });
}



