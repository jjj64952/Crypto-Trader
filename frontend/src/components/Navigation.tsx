"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { PriceTickerCompact } from "./PriceDisplay";
import {
  LayoutDashboard,
  Lightbulb,
  BarChart3,
  History,
} from "lucide-react";

const NAV_ITEMS = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard },
  { href: "/strategies", label: "Strategies", icon: Lightbulb },
  { href: "/scenarios", label: "Scenarios", icon: BarChart3 },
  { href: "/trades", label: "Trade Log", icon: History },
];

export function Navigation() {
  const pathname = usePathname();

  return (
    <nav className="sticky top-0 z-50 w-full bg-background/80 backdrop-blur-md border-b border-slate-800">
      <div className="container-main">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center gap-8">
            <Link href="/" className="flex items-center gap-3 group">
              <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center text-white font-bold text-sm shadow-lg shadow-primary/20 group-hover:shadow-primary/40 transition-all duration-300">
                GMX
              </div>
              <div className="flex flex-col">
                <span className="font-bold text-sm sm:text-base text-slate-100 leading-none">Paper Trader</span>
                <span className="text-[10px] text-slate-400 font-mono uppercase tracking-wider mt-0.5">XRP/USD</span>
              </div>
            </Link>

            {/* Nav Links */}
            <div className="hidden md:flex items-center gap-1">
              {NAV_ITEMS.map((item) => {
                const isActive = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={cn(
                      "flex items-center gap-2 px-3 py-1.5 rounded-md text-sm font-medium transition-all duration-200",
                      isActive
                        ? "bg-slate-800 text-primary shadow-sm border border-slate-700"
                        : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
                    )}
                  >
                    <item.icon className={cn("w-4 h-4", isActive ? "text-primary" : "text-slate-500 group-hover:text-slate-400")} />
                    {item.label}
                  </Link>
                );
              })}
            </div>
          </div>

          {/* Price Ticker */}
          <div className="flex items-center gap-4">
            <PriceTickerCompact />
          </div>
        </div>
      </div>
    </nav>
  );
}
