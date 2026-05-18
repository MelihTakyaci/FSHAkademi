"use client";

import { useState } from "react";
import { Loader2, Send, RotateCcw } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";

interface InferenceResult {
  id: string;
  risk_probability: number;
  risk_level: "low" | "medium" | "high";
  risk_signals: { label: string; severity: string; detail: string }[];
}

const DEFAULT_FORM = {
  total_clicks: "450",
  total_sessions: "12",
  n_submissions: "2",
  mean_score: "62",
  num_of_prev_attempts: "0",
  studied_credits: "60",
  imd_band_ord: "5",
  education_ord: "2",
  age_ord: "0",
  is_female: "0",
  has_disability: "0",
  reg_days_before_start: "90",
  late_ratio: "0.0",
  activity_entropy: "1.8",
  clicks_trend_slope: "2.5",
};

const FIELDS: { name: keyof typeof DEFAULT_FORM; label: string; group: string }[] = [
  { name: "total_clicks", label: "Toplam Tıklama", group: "VLE" },
  { name: "total_sessions", label: "Aktif Gün", group: "VLE" },
  { name: "activity_entropy", label: "Aktivite Entropisi", group: "VLE" },
  { name: "clicks_trend_slope", label: "Trend Eğimi", group: "VLE" },
  { name: "n_submissions", label: "Teslim Sayısı", group: "Assessment" },
  { name: "mean_score", label: "Ortalama Puan", group: "Assessment" },
  { name: "late_ratio", label: "Geç Teslim Oranı", group: "Assessment" },
  { name: "num_of_prev_attempts", label: "Önceki Deneme", group: "Demografik" },
  { name: "studied_credits", label: "Alınan Kredi", group: "Demografik" },
  { name: "imd_band_ord", label: "IMD Bandı (0-9)", group: "Demografik" },
  { name: "education_ord", label: "Eğitim (0-4)", group: "Demografik" },
  { name: "age_ord", label: "Yaş (0-2)", group: "Demografik" },
  { name: "is_female", label: "Kadın (0/1)", group: "Demografik" },
  { name: "has_disability", label: "Engellilik (0/1)", group: "Demografik" },
  { name: "reg_days_before_start", label: "Kayıt Farkı (gün)", group: "Kayıt" },
];

export function RealtimeInference() {
  const [form, setForm] = useState(DEFAULT_FORM);
  const [result, setResult] = useState<InferenceResult | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setResult(null);
    try {
      const payload = Object.fromEntries(
        Object.entries(form).map(([k, v]) => [k, parseFloat(v) || 0]),
      );
      const res = await fetch("/api/inference", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (data.success) setResult(data.result);
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    setForm(DEFAULT_FORM);
    setResult(null);
  }

  const riskColor = (level: string) => {
    if (level === "high") return "text-red-500";
    if (level === "medium") return "text-amber-500";
    return "text-emerald-500";
  };

  const riskLabel = (level: string) => {
    if (level === "high") return "Yüksek Risk";
    if (level === "medium") return "Orta Risk";
    return "Düşük Risk";
  };

  const progressColor = (level: string) => {
    if (level === "high") return "[&>div]:bg-red-500";
    if (level === "medium") return "[&>div]:bg-amber-500";
    return "[&>div]:bg-emerald-500";
  };

  const groups = [...new Set(FIELDS.map((f) => f.group))];

  return (
    <div className="grid gap-6 lg:grid-cols-5">
      {/* Form */}
      <Card className="lg:col-span-3">
        <CardHeader>
          <CardTitle>Öğrenci Verilerini Girin</CardTitle>
          <CardDescription>Alanları doldurup &quot;Tahmin Yap&quot; butonuna tıklayın — sonuç /api/inference endpoint&apos;inden döner.</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-6">
            {groups.map((group) => (
              <div key={group}>
                <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">{group}</p>
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                  {FIELDS.filter((f) => f.group === group).map((field) => (
                    <div key={field.name} className="space-y-1">
                      <Label htmlFor={field.name} className="text-xs">{field.label}</Label>
                      <Input
                        id={field.name}
                        type="number"
                        step="any"
                        value={form[field.name]}
                        onChange={(e) => setForm({ ...form, [field.name]: e.target.value })}
                        className="h-9 font-mono text-sm"
                      />
                    </div>
                  ))}
                </div>
              </div>
            ))}

            <div className="flex gap-2">
              <Button type="submit" disabled={loading}>
                {loading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Send className="mr-2 h-4 w-4" />}
                Tahmin Yap
              </Button>
              <Button type="button" variant="outline" onClick={reset}>
                <RotateCcw className="mr-2 h-4 w-4" />
                Sıfırla
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      {/* Result */}
      <div className="space-y-4 lg:col-span-2">
        {loading && (
          <Card>
            <CardContent className="space-y-4 p-6">
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Loader2 className="h-4 w-4 animate-spin" />
                Model işleniyor…
              </div>
              <Skeleton className="h-20 w-full" />
              <Skeleton className="h-32 w-full" />
            </CardContent>
          </Card>
        )}

        {result && !loading && (
          <>
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-sm">Tahmin Sonucu</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="text-center">
                  <p className={`text-4xl font-bold ${riskColor(result.risk_level)}`}>
                    %{(result.risk_probability * 100).toFixed(1)}
                  </p>
                  <Badge variant={result.risk_level === "high" ? "destructive" : result.risk_level === "medium" ? "secondary" : "outline"} className="mt-2">
                    {riskLabel(result.risk_level)}
                  </Badge>
                </div>
                <Progress value={result.risk_probability * 100} className={progressColor(result.risk_level)} />
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>Düşük</span>
                  <span>θ = 0.41</span>
                  <span>Yüksek</span>
                </div>
              </CardContent>
            </Card>

            {result.risk_signals.length > 0 && (
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm">Risk Sinyalleri</CardTitle>
                </CardHeader>
                <CardContent className="space-y-2">
                  {result.risk_signals.map((sig, i) => (
                    <div key={i} className="flex items-start gap-2 rounded-md bg-muted/50 p-2.5">
                      <Badge
                        variant={sig.severity === "high" ? "destructive" : sig.severity === "medium" ? "secondary" : "outline"}
                        className="mt-0.5 shrink-0 text-xs"
                      >
                        {sig.severity === "high" ? "!" : sig.severity === "medium" ? "~" : "○"}
                      </Badge>
                      <div>
                        <p className="text-sm font-medium">{sig.label}</p>
                        <p className="text-xs text-muted-foreground">{sig.detail}</p>
                      </div>
                    </div>
                  ))}
                </CardContent>
              </Card>
            )}
          </>
        )}

        {!result && !loading && (
          <Card>
            <CardContent className="flex flex-col items-center justify-center gap-2 p-10 text-center text-muted-foreground">
              <Send className="h-8 w-8" />
              <p className="text-sm">Formu doldurup tahmin yapın</p>
              <p className="text-xs">Sonuçlar burada görünecek</p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}

function Skeleton({ className }: { className?: string }) {
  return <div className={`animate-pulse rounded-md bg-muted ${className || ""}`} />;
}
