"use client";

import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";
import { cutoffMetrics } from "@/lib/ouladMetrics";

const METRIC_MAP: Record<string, { key: string; color: string }> = {
  "ROC-AUC": { key: "rocAuc", color: "var(--chart-1)" },
  "PR-AUC": { key: "prAuc", color: "var(--chart-2)" },
  "Risk Recall": { key: "recall", color: "var(--chart-5)" },
  "Risk F1": { key: "f1", color: "var(--chart-3)" },
};

interface Props {
  metrics: string[];
  height?: number;
}

export function CutoffPerformanceChart({ metrics, height = 280 }: Props) {
  const data = cutoffMetrics.map((m) => ({
    name: m.cutoff,
    ...Object.fromEntries(metrics.map((metric) => [metric, (m as unknown as Record<string, unknown>)[METRIC_MAP[metric].key]])),
  }));

  return (
    <ResponsiveContainer width="100%" height={height}>
      <LineChart data={data} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis dataKey="name" tick={{ fontSize: 12 }} stroke="var(--muted-foreground)" />
        <YAxis domain={[0.5, 1]} tick={{ fontSize: 12 }} stroke="var(--muted-foreground)" />
        <Tooltip
          contentStyle={{ backgroundColor: "var(--card)", border: "1px solid var(--border)", borderRadius: 8 }}
          labelStyle={{ color: "var(--foreground)" }}
          formatter={(value) => typeof value === "number" ? value.toFixed(3) : value}
        />
        <Legend />
        {metrics.map((metric) => (
          <Line
            key={metric}
            type="monotone"
            dataKey={metric}
            stroke={METRIC_MAP[metric].color}
            strokeWidth={2.5}
            dot={{ r: 5, strokeWidth: 2 }}
            activeDot={{ r: 7 }}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
