"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { cutoffMetrics } from "@/lib/ouladMetrics";
import { cn } from "@/lib/utils";
import { CutoffPerformanceChart } from "@/components/charts/cutoff-performance-chart";
import { ModelComparisonChart } from "@/components/charts/model-comparison-chart";
import { ConfusionMatrixCard } from "@/components/charts/confusion-matrix-card";

const cutoffLabels = ["Gün 7", "Gün 14", "Gün 30", "Gün 60"];
type MetricKey = "rocAuc" | "recall" | "f1" | "prAuc";

const metricOptions: { key: MetricKey; label: string }[] = [
  { key: "rocAuc", label: "ROC-AUC" },
  { key: "recall", label: "Recall" },
  { key: "f1", label: "F1" },
  { key: "prAuc", label: "PR-AUC" },
];

export default function PerformancePage() {
  const [selectedCutoff, setSelectedCutoff] = useState("Gün 30");
  const [selectedMetric, setSelectedMetric] = useState<MetricKey>("rocAuc");

  return (
    <div className="mx-auto max-w-7xl space-y-8 px-4 py-8 sm:px-6">
      <section className="space-y-1">
        <h1 className="text-3xl font-bold tracking-tight">Performans Karşılaştırması</h1>
        <p className="text-muted-foreground">
          XGBoost (Tuned) — Dört zaman kesiti performans evrimi ve model karşılaştırması
        </p>
      </section>

      {/* Line Charts */}
      <section className="space-y-3" data-tour="metric-charts">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">Metrik Evrimi</h2>
        <div className="grid gap-4 lg:grid-cols-2">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">ROC-AUC / PR-AUC</CardTitle>
            </CardHeader>
            <CardContent>
              <CutoffPerformanceChart metrics={["ROC-AUC", "PR-AUC"]} height={280} />
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">Risk Recall / Risk F1</CardTitle>
            </CardHeader>
            <CardContent>
              <CutoffPerformanceChart metrics={["Risk Recall", "Risk F1"]} height={280} />
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Model Comparison */}
      <section className="space-y-3" data-tour="model-comparison">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">Model Karşılaştırması</h2>
        <div className="flex flex-wrap items-center gap-2">
          {cutoffLabels.map((c) => (
            <button
              key={c}
              onClick={() => setSelectedCutoff(c)}
              className={cn(
                "rounded-md px-3 py-1.5 text-xs font-medium transition-colors",
                selectedCutoff === c
                  ? "bg-primary text-primary-foreground"
                  : "bg-muted text-muted-foreground hover:bg-muted/80",
              )}
            >
              {c}
            </button>
          ))}
          <span className="text-muted-foreground">|</span>
          {metricOptions.map((opt) => (
            <button
              key={opt.key}
              onClick={() => setSelectedMetric(opt.key)}
              className={cn(
                "rounded-md px-3 py-1.5 text-xs font-medium transition-colors",
                selectedMetric === opt.key
                  ? "bg-chart-1 text-primary-foreground"
                  : "bg-muted text-muted-foreground hover:bg-muted/80",
              )}
            >
              {opt.label}
            </button>
          ))}
        </div>
        <Card>
          <CardContent className="pt-6">
            <ModelComparisonChart selectedCutoff={selectedCutoff} metric={selectedMetric} height={300} />
          </CardContent>
        </Card>
      </section>

      {/* Confusion Matrices */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">Karmaşıklık Matrisleri — XGBoost Tuned</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {cutoffMetrics.map((m) => (
            <ConfusionMatrixCard key={m.cutoff} metrics={m} />
          ))}
        </div>
      </section>

      {/* Interpretation */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">Yorumlama</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          {[
            { cutoff: "Gün 7", text: "Yalnızca VLE tıklama verileri ve demografik bilgilerle çalışır. Assessment verisi neredeyse yok (%4.3). Recall yüksektir (%86.1) ancak precision düşüktür (%64.8)." },
            { cutoff: "Gün 14", text: "VLE verisi zenginleşir, az sayıda assessment verisi eklenir. AUC 0.80 eşiğini geçer — istatistiksel olarak \"iyi\" sınıflandırıcı kategorisindedir." },
            { cutoff: "Gün 30", text: "Operasyonel en iyi denge noktasıdır. Öğrencilerin %65'inin en az bir değerlendirmesi mevcuttur. AUC = 0.858, Recall = %81.8." },
            { cutoff: "Gün 60", text: "En yüksek genel performansı sunar (AUC = 0.902). Precision-recall dengesi en iyi seviyededir. Ancak 2 ay geçtiğinden \"erken\" uyarı avantajı azalır." },
          ].map((item) => (
            <Card key={item.cutoff}>
              <CardContent className="p-4">
                <Badge variant="outline" className="mb-2">{item.cutoff}</Badge>
                <p className="text-sm text-muted-foreground leading-relaxed">{item.text}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
}
