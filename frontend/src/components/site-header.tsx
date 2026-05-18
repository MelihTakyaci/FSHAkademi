"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { GraduationCap, BarChart3, Brain, BookOpen, HelpCircle } from "lucide-react";
import { cn } from "@/lib/utils";
import { useTour } from "@/components/tutorial/tour-provider";

const NAV = [
  { href: "/", label: "Genel Bakış", icon: GraduationCap },
  { href: "/performance", label: "Performans", icon: BarChart3 },
  { href: "/inference", label: "Risk Tahmini", icon: Brain },
  { href: "/methodology", label: "Metodoloji", icon: BookOpen },
];

export function SiteHeader() {
  const pathname = usePathname();
  const { startTour, isActive } = useTour();

  return (
    <header className="sticky top-0 z-50 w-full border-b bg-background/80 backdrop-blur-sm">
      <div className="mx-auto flex h-14 max-w-7xl items-center gap-6 px-4 sm:px-6">
        <Link href="/" className="flex items-center gap-2 font-semibold tracking-tight">
          <div className="flex h-7 w-7 items-center justify-center rounded-md bg-primary text-primary-foreground">
            <GraduationCap className="h-4 w-4" />
          </div>
          <span className="hidden sm:inline">OULAD EWS</span>
        </Link>

        <nav className="flex items-center gap-1">
          {NAV.map(({ href, label, icon: Icon }) => {
            const active = pathname === href;
            return (
              <Link
                key={href}
                href={href}
                className={cn(
                  "flex items-center gap-1.5 rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
                  active
                    ? "bg-accent text-accent-foreground"
                    : "text-muted-foreground hover:bg-accent/50 hover:text-foreground",
                )}
              >
                <Icon className="h-4 w-4" />
                <span className="hidden md:inline">{label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="ml-auto">
          <button
            onClick={startTour}
            disabled={isActive}
            className="flex h-8 w-8 items-center justify-center rounded-full text-muted-foreground transition-colors hover:bg-accent hover:text-foreground"
            title="Rehberi Başlat"
          >
            <HelpCircle className="h-4.5 w-4.5" />
          </button>
        </div>
      </div>
    </header>
  );
}
