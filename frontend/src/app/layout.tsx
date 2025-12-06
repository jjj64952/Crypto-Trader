import type { Metadata } from "next";
import { Providers } from "./providers";
import "./globals.css";
import { Navigation } from "@/components/Navigation";

export const metadata: Metadata = {
  title: "GMX Paper Trader | XRP/USD",
  description: "Professional paper trading simulator for GMX perpetuals on XRP/USD.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="antialiased bg-background text-foreground min-h-screen bg-grid-pattern font-display selection:bg-primary/30 selection:text-primary-foreground">
        <Providers>
          <div className="min-h-screen flex flex-col">
            <Navigation />
            <main className="flex-1 container-main py-8">
              {children}
            </main>
          </div>
        </Providers>
      </body>
    </html>
  );
}
