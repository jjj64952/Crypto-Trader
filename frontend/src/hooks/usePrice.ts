"use client";

import { useQuery } from "@tanstack/react-query";
import { pricesApi, PriceData, PriceHistory } from "@/lib/api";
import { useState, useEffect } from "react";

export function useCurrentPrice() {
  return useQuery({
    queryKey: ["price", "current"],
    queryFn: pricesApi.getCurrent,
    refetchInterval: 2000, // Poll every 2 seconds
  });
}

export function usePriceHistory(hours = 24) {
  return useQuery({
    queryKey: ["price", "history", hours],
    queryFn: () => pricesApi.getHistory(hours),
    refetchInterval: 30000, // Refresh every 30 seconds
  });
}

export function usePriceStream() {
  const [price, setPrice] = useState<PriceData | null>(null);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    const eventSource = new EventSource("/api/prices/stream");

    eventSource.onopen = () => {
      setIsConnected(true);
    };

    eventSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        setPrice(data);
      } catch (e) {
        console.error("Failed to parse price data:", e);
      }
    };

    eventSource.onerror = () => {
      setIsConnected(false);
      eventSource.close();
    };

    return () => {
      eventSource.close();
    };
  }, []);

  return { price, isConnected };
}



