import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Professional Fintech Dark Theme (Slate-based)
        background: "#0f172a", // slate-900
        surface: "#1e293b", // slate-800
        surfaceHighlight: "#334155", // slate-700
        
        // Refined Slate Scale
        slate: {
          50: "#f8fafc",
          100: "#f1f5f9",
          200: "#e2e8f0",
          300: "#cbd5e1",
          400: "#94a3b8",
          500: "#64748b",
          600: "#475569",
          700: "#334155",
          800: "#1e293b",
          900: "#0f172a",
          950: "#020617",
        },
        
        // Semantic Colors
        primary: {
          DEFAULT: "#3b82f6", // blue-500
          hover: "#2563eb", // blue-600
          light: "rgba(59, 130, 246, 0.1)",
        },
        success: {
          DEFAULT: "#10b981", // emerald-500
          hover: "#059669", // emerald-600
          light: "rgba(16, 185, 129, 0.1)",
        },
        error: {
          DEFAULT: "#ef4444", // red-500
          hover: "#dc2626", // red-600
          light: "rgba(239, 68, 68, 0.1)",
        },
        danger: {
          DEFAULT: "#ef4444", // red-500
          hover: "#dc2626", // red-600
          light: "rgba(239, 68, 68, 0.1)",
        },
        warning: {
          DEFAULT: "#f59e0b", // amber-500
          hover: "#d97706", // amber-600
          light: "rgba(245, 158, 11, 0.1)",
        },
        
        // Legacy mapping for compatibility (optional, but good for safety)
        midnight: {
          50: "#f8fafc",
          100: "#f1f5f9",
          200: "#e2e8f0",
          300: "#cbd5e1",
          400: "#94a3b8",
          500: "#64748b",
          600: "#475569",
          700: "#334155",
          800: "#1e293b",
          900: "#0f172a",
          950: "#020617",
        },
        neon: {
          green: "#10b981",
          red: "#ef4444",
          blue: "#3b82f6",
          purple: "#8b5cf6",
          yellow: "#f59e0b",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      boxShadow: {
        'glass': '0 8px 32px 0 rgba(0, 0, 0, 0.37)',
        'glow-sm': '0 0 10px rgba(59, 130, 246, 0.3)',
        'glow-md': '0 0 20px rgba(59, 130, 246, 0.4)',
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
        'gradient-subtle': 'linear-gradient(to bottom right, var(--tw-gradient-stops))',
      }
    },
  },
  plugins: [],
};

export default config;
