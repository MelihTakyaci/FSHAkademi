"use client";

import { useState } from "react";
import {
  UserRound,
  AlertTriangle,
  ShieldCheck,
  AlertCircle,
  Loader2,
  ArrowRight,
  RotateCcw,
} from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { cn } from "@/lib/utils";

interface StudentProfile {
  id: string;
  name: string;
  description: string;
  riskHint: "high" | "medium" | "low";
  avatar: string;
  data: Record<string, number>;
}

const SAMPLE_STUDENTS: StudentProfile[] = [
  {
    id: "sample-1",
    name: "Ogrenci A — Yuksek Risk",
    description:
      "Platform etkilesimi cok dusuk, hic odev teslimi yok, gec kayit yapilmis. Tipik bir \"hayalet\" profili.",
    riskHint: "high",
    avatar: "A",
    data: {
      total_clicks: 45,
      total_sessions: 3,
      n_submissions: 0,
      mean_score: 0,
      num_of_prev_attempts: 1,
      studied_credits: 60,
      imd_band_ord: 2,
      education_ord: 1,
      age_ord: 0,
      is_female: 0,
      has_disability: 0,
      reg_days_before_start: 5,
      late_ratio: 0,
      activity_entropy: 0.4,
      clicks_trend_slope: -8.2,
    },
  },
  {
    id: "sample-2",
    name: "Ogrenci B — Yuksek Risk",
    description:
      "Odev teslim etmis ama puanlari cok dusuk, gec teslim orani yuksek, azalan katilim trendi.",
    riskHint: "high",
    avatar: "B",
    data: {
      total_clicks: 180,
      total_sessions: 8,
      n_submissions: 3,
      mean_score: 28,
      num_of_prev_attempts: 2,
      studied_credits: 90,
      imd_band_ord: 1,
      education_ord: 1,
      age_ord: 1,
      is_female: 1,
      has_disability: 0,
      reg_days_before_start: 30,
      late_ratio: 0.67,
      activity_entropy: 0.9,
      clicks_trend_slope: -4.5,
    },
  },
  {
    id: "sample-3",
    name: "Ogrenci C — Orta Risk",
    description:
      "Ortalama platform kullanimi, puanlar sinirda, bazi odevler gec. Ek destek ile basarili olabilir.",
    riskHint: "medium",
    avatar: "C",
    data: {
      total_clicks: 350,
      total_sessions: 14,
      n_submissions: 3,
      mean_score: 52,
      num_of_prev_attempts: 1,
      studied_credits: 60,
      imd_band_ord: 4,
      education_ord: 2,
      age_ord: 0,
      is_female: 0,
      has_disability: 0,
      reg_days_before_start: 60,
      late_ratio: 0.33,
      activity_entropy: 1.5,
      clicks_trend_slope: 0.8,
    },
  },
  {
    id: "sample-4",
    name: "Ogrenci D — Orta Risk",
    description:
      "Iyi etkilesim ama duzenli calismaya henuz oturmamis. Entropi dusuk, tek tip aktivite.",
    riskHint: "medium",
    avatar: "D",
    data: {
      total_clicks: 420,
      total_sessions: 11,
      n_submissions: 2,
      mean_score: 58,
      num_of_prev_attempts: 0,
      studied_credits: 120,
      imd_band_ord: 6,
      education_ord: 2,
      age_ord: 0,
      is_female: 1,
      has_disability: 0,
      reg_days_before_start: 45,
      late_ratio: 0.0,
      activity_entropy: 1.1,
      clicks_trend_slope: 1.2,
    },
  },
  {
    id: "sample-5",
    name: "Ogrenci E — Dusuk Risk",
    description:
      "Aktif platform kullanimi, iyi puanlar, duzgun teslim. Basarili bir ogrenci profili.",
    riskHint: "low",
    avatar: "E",
    data: {
      total_clicks: 820,
      total_sessions: 25,
      n_submissions: 4,
      mean_score: 74,
      num_of_prev_attempts: 0,
      studied_credits: 60,
      imd_band_ord: 7,
      education_ord: 3,
      age_ord: 0,
      is_female: 1,
      has_disability: 0,
      reg_days_before_start: 120,
      late_ratio: 0.0,
      activity_entropy: 2.3,
      clicks_trend_slope: 4.1,
    },
  },
  {
    id: "sample-6",
    name: "Ogrenci F — Dusuk Risk",
    description:
      "Cok yuksek etkilesim, yuksek puanlar, erken kayit. \"Star ogrenci\" profili.",
    riskHint: "low",
    avatar: "F",
    data: {
      total_clicks: 1450,
      total_sessions: 28,
      n_submissions: 5,
      mean_score: 88,
      num_of_prev_attempts: 0,
      studied_credits: 60,
      imd_band_ord: 8,
      education_ord: 4,
      age_ord: 0,
      is_female: 0,
      has_disability: 0,
      reg_days_before_start: 180,
      late_ratio: 0.0,
      activity_entropy: 2.8,
      clicks_trend_slope: 6.5,
    },
  },
];

interface PredictionResult {
  id: string;
  risk_probability: number;
  risk_level: "low" | "medium" | "high";
  risk_signals: { label: string; severity: string; detail: string }[];
}

const riskConfig = {
  high: {
    color: "text-red-500",
    bg: "bg-red-500/10 border-red-500/20",
    icon: AlertTriangle,
    label: "Yuksek Risk",
    badge: "destructive" as const,
    progress: "[&>div]:bg-red-500",
  },
  medium: {
    color: "text-amber-500",
    bg: "bg-amber-500/10 border-amber-500/20",
    icon: AlertCircle,
    label: "Orta Risk",
    badge: "secondary" as const,
    progress: "[&>div]:bg-amber-500",
  },
  low: {
    color: "text-emerald-500",
    bg: "bg-emerald-500/10 border-emerald-500/20",
    icon: ShieldCheck,
    label: "Dusuk Risk",
    badge: "outline" as const,
    progress: "[&>div]:bg-emerald-500",
  },
};

export function SamplePredictions() {
  const [results, setResults] = useState<Record<string, PredictionResult>>({});
  const [loading, setLoading] = useState<Record<string, boolean>>({});
  const [allLoading, setAllLoading] = useState(false);

  async function predict(profile: StudentProfile) {
    setLoading((p) => ({ ...p, [profile.id]: true }));
    try {
      const res = await fetch("/api/inference", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(profile.data),
      });
      const data = await res.json();
      if (data.success) {
        setResults((p) => ({ ...p, [profile.id]: data.result }));
      }
    } finally {
      setLoading((p) => ({ ...p, [profile.id]: false }));
    }
  }

  async function predictAll() {
    setAllLoading(true);
    const pending = SAMPLE_STUDENTS.filter((s) => !results[s.id]);
    await Promise.all(pending.map((s) => predict(s)));
    setAllLoading(false);
  }

  function resetAll() {
    setResults({});
  }

  const hasAnyResult = Object.keys(results).length > 0;
  const allDone = SAMPLE_STUDENTS.every((s) => results[s.id]);

  return (
    <div className="space-y-4" data-tour="sample-predictions">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-semibold">Ornek Ogrenci Profilleri</h3>
          <p className="text-xs text-muted-foreground">
            Hazir profillere tiklayarak aninda risk tahmini yapin
          </p>
        </div>
        <div className="flex gap-2">
          {!allDone && (
            <Button
              size="sm"
              onClick={predictAll}
              disabled={allLoading}
            >
              {allLoading ? (
                <Loader2 className="mr-2 h-3.5 w-3.5 animate-spin" />
              ) : (
                <ArrowRight className="mr-2 h-3.5 w-3.5" />
              )}
              Tumunu Tahmin Et
            </Button>
          )}
          {hasAnyResult && (
            <Button size="sm" variant="outline" onClick={resetAll}>
              <RotateCcw className="mr-2 h-3.5 w-3.5" />
              Sifirla
            </Button>
          )}
        </div>
      </div>

      {/* Grid */}
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {SAMPLE_STUDENTS.map((profile) => {
          const result = results[profile.id];
          const isLoading = loading[profile.id];
          const hintConfig = riskConfig[profile.riskHint];

          return (
            <Card
              key={profile.id}
              className={cn(
                "relative overflow-hidden transition-all duration-200",
                !result && !isLoading && "cursor-pointer hover:border-primary/50 hover:shadow-md",
                result && "border-l-2",
                result?.risk_level === "high" && "border-l-red-500",
                result?.risk_level === "medium" && "border-l-amber-500",
                result?.risk_level === "low" && "border-l-emerald-500",
              )}
              onClick={() => !result && !isLoading && predict(profile)}
            >
              <CardContent className="p-4">
                {/* Profile header */}
                <div className="mb-3 flex items-start gap-3">
                  <div
                    className={cn(
                      "flex h-10 w-10 shrink-0 items-center justify-center rounded-full border text-sm font-bold",
                      result
                        ? riskConfig[result.risk_level].bg
                        : hintConfig.bg,
                      result
                        ? riskConfig[result.risk_level].color
                        : hintConfig.color,
                    )}
                  >
                    {profile.avatar}
                  </div>
                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-semibold leading-tight">
                      {profile.name}
                    </p>
                    <p className="mt-1 text-xs leading-relaxed text-muted-foreground">
                      {profile.description}
                    </p>
                  </div>
                </div>

                {/* Key stats */}
                <div className="mb-3 grid grid-cols-4 gap-1.5">
                  {[
                    { label: "Tiklama", value: profile.data.total_clicks },
                    { label: "Oturum", value: profile.data.total_sessions },
                    { label: "Teslim", value: profile.data.n_submissions },
                    { label: "Puan", value: profile.data.mean_score },
                  ].map((s) => (
                    <div
                      key={s.label}
                      className="rounded-md bg-muted/50 px-2 py-1.5 text-center"
                    >
                      <p className="font-mono text-xs font-semibold">
                        {s.value}
                      </p>
                      <p className="text-[10px] text-muted-foreground">
                        {s.label}
                      </p>
                    </div>
                  ))}
                </div>

                {/* Loading state */}
                {isLoading && (
                  <div className="flex items-center gap-2 rounded-md bg-muted/50 p-3">
                    <Loader2 className="h-4 w-4 animate-spin text-muted-foreground" />
                    <span className="text-xs text-muted-foreground">
                      Model isleniyor...
                    </span>
                  </div>
                )}

                {/* Result */}
                {result && !isLoading && (
                  <div className="space-y-2">
                    <div className="flex items-center justify-between rounded-md bg-muted/50 p-3">
                      <div className="flex items-center gap-2">
                        {(() => {
                          const Icon = riskConfig[result.risk_level].icon;
                          return (
                            <Icon
                              className={cn(
                                "h-4 w-4",
                                riskConfig[result.risk_level].color,
                              )}
                            />
                          );
                        })()}
                        <span
                          className={cn(
                            "text-lg font-bold",
                            riskConfig[result.risk_level].color,
                          )}
                        >
                          %{(result.risk_probability * 100).toFixed(1)}
                        </span>
                      </div>
                      <Badge variant={riskConfig[result.risk_level].badge}>
                        {riskConfig[result.risk_level].label}
                      </Badge>
                    </div>
                    <Progress
                      value={result.risk_probability * 100}
                      className={cn(
                        "h-1.5",
                        riskConfig[result.risk_level].progress,
                      )}
                    />
                    {result.risk_signals.length > 0 && (
                      <div className="space-y-1 pt-1">
                        {result.risk_signals.slice(0, 3).map((sig, i) => (
                          <div
                            key={i}
                            className="flex items-center gap-1.5 text-xs text-muted-foreground"
                          >
                            <span
                              className={cn(
                                "h-1.5 w-1.5 shrink-0 rounded-full",
                                sig.severity === "high"
                                  ? "bg-red-500"
                                  : sig.severity === "medium"
                                    ? "bg-amber-500"
                                    : "bg-emerald-500",
                              )}
                            />
                            {sig.label}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Click prompt */}
                {!result && !isLoading && (
                  <div className="flex items-center justify-center gap-1.5 rounded-md border border-dashed p-2 text-xs text-muted-foreground">
                    <UserRound className="h-3.5 w-3.5" />
                    Tahmin icin tiklayin
                  </div>
                )}
              </CardContent>
            </Card>
          );
        })}
      </div>

      <p className="text-[11px] text-muted-foreground">
        Simulasyon — Tahminler kural tabanli simulasyondur, gercek model cikarimi icin Python backend gereklidir.
      </p>
    </div>
  );
}
