"use client";

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { allModelsMetrics } from "@/lib/ouladMetrics";

const METRIC_MAP: Record<string, string> = {
  rocAuc: "rocAuc",
  recall: "recall",
  f1: "f1",
  prAuc: "prAuc",
};

const MODEL_COLORS: Record<string, string> = {
  Dummy: "var(--muted-foreground)",
  LogReg: "var(--chart-1)",
  RF: "var(--chart-2)",
  "XGB Default": "var(--chart-3)",
  "XGB Tuned": "var(--chart-5)",
};

interface Props {
  selectedCutoff: string;
  metric: string;
  height?: number;
}

export function ModelComparisonChart({ selectedCutoff, metric, height = 300 }: Props) {
  const key = METRIC_MAP[metric] || "rocAuc";
  const data = allModelsMetrics
    .filter((m) => m.cutoff === selectedCutoff)
    .map((m) => ({
      model: m.model,
      value: (m as Record<string, unknown>)[key] as number,
    }));

  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
        <XAxis dataKey="model" tick={{ fontSize: 11 }} stroke="var(--muted-foreground)" />
        <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} stroke="var(--muted-foreground)" />
        <Tooltip
          contentStyle={{ backgroundColor: "var(--card)", border: "1px solid var(--border)", borderRadius: 8 }}
          formatter={(value) => typeof value === "number" ? value.toFixed(3) : value}
        />
        <Bar dataKey="value" radius={[4, 4, 0, 0]}>
          {data.map((entry) => (
            <Cell key={entry.model} fill={MODEL_COLORS[entry.model] || "var(--chart-1)"} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
