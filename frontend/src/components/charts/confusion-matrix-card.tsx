"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { CutoffMetrics } from "@/lib/ouladMetrics";

interface Props {
  metrics: CutoffMetrics;
}

export function ConfusionMatrixCard({ metrics: m }: Props) {
  const total = m.tp + m.fp + m.fn + m.tn;
  const pct = (v: number) => `${((v / total) * 100).toFixed(1)}%`;

  const cells = [
    { label: "TN", value: m.tn, pct: pct(m.tn), className: "bg-emerald-500/10 text-emerald-400" },
    { label: "FP", value: m.fp, pct: pct(m.fp), className: "bg-amber-500/10 text-amber-400" },
    { label: "FN", value: m.fn, pct: pct(m.fn), className: "bg-red-500/10 text-red-400" },
    { label: "TP", value: m.tp, pct: pct(m.tp), className: "bg-blue-500/10 text-blue-400" },
  ];

  return (
    <Card>
      <CardHeader className="pb-2">
        <CardTitle className="flex items-center gap-2 text-sm">
          {m.cutoff}
          {m.cutoffDay === 30 && <Badge variant="secondary" className="text-xs">OPS</Badge>}
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-2 gap-1.5">
          {cells.map((cell) => (
            <div key={cell.label} className={`flex flex-col items-center rounded-md p-2.5 ${cell.className}`}>
              <span className="text-xs font-medium opacity-70">{cell.label}</span>
              <span className="text-lg font-bold">{cell.value.toLocaleString("tr-TR")}</span>
              <span className="text-xs opacity-60">{cell.pct}</span>
            </div>
          ))}
        </div>
        <div className="mt-2 flex justify-between text-xs text-muted-foreground">
          <span>θ = {m.threshold}</span>
          <span>N = {total.toLocaleString("tr-TR")}</span>
        </div>
      </CardContent>
    </Card>
  );
}
