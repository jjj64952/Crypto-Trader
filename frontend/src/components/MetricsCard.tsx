"use client";

import { cn } from "@/lib/utils";
import { LucideIcon } from "lucide-react";

interface MetricsCardProps {
  title: string;
  value: string;
  subtitle?: string;
  icon?: LucideIcon;
  trend?: "up" | "down" | "neutral";
  className?: string;
}

export function MetricsCard({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  className,
}: MetricsCardProps) {
  return (
    <div className={cn("card", className)}>
      <div className="card-body">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-medium text-slate-400">{title}</p>
            <p
              className={cn(
                "text-2xl font-bold font-mono mt-2 tracking-tight",
                trend === "up" && "text-success",
                trend === "down" && "text-error",
                trend === "neutral" && "text-slate-100"
              )}
            >
              {value}
            </p>
            {subtitle && <p className="text-xs text-slate-500 mt-1">{subtitle}</p>}
          </div>
          {Icon && (
            <div
              className={cn(
                "w-10 h-10 rounded-lg flex items-center justify-center shadow-sm",
                trend === "up" && "bg-success/10 text-success border border-success/20",
                trend === "down" && "bg-error/10 text-error border border-error/20",
                trend === "neutral" && "bg-slate-800 text-slate-400 border border-slate-700"
              )}
            >
              <Icon className="w-5 h-5" />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

interface MetricsGridProps {
  children: React.ReactNode;
}

export function MetricsGrid({ children }: MetricsGridProps) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-6">
      {children}
    </div>
  );
}
