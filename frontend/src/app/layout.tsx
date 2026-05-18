import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { SiteHeader } from "@/components/site-header";
import { TourProvider } from "@/components/tutorial/tour-provider";

const geistSans = Geist({ variable: "--font-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "OULAD Erken Uyarı Sistemi",
  description: "Öğrenme analitiği verileriyle akademik risk tahmini — OULAD zaman kesitli erken uyarı karar destek prototipi.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="tr" className={`${geistSans.variable} ${geistMono.variable} dark`} suppressHydrationWarning>
      <body className="min-h-screen flex flex-col antialiased">
        <TourProvider>
          <SiteHeader />
          <main className="flex-1">{children}</main>
          <footer className="border-t py-4 text-center text-xs text-muted-foreground">
            FSH Akademi — Akademik Erken Uyarı Sistemi Prototipi — 2026
          </footer>
        </TourProvider>
      </body>
    </html>
  );
}
