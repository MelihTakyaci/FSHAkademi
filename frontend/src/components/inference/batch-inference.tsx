"use client";

import { useState, useRef, useCallback } from "react";
import { FileSpreadsheet, X, Play, Loader2 } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";
import * as XLSX from "xlsx";

interface ParsedRow {
  id: string;
  module: string;
  total_clicks: number;
  total_sessions: number;
  n_submissions: number;
  mean_score: number;
  num_of_prev_attempts: number;
  studied_credits: number;
  imd_band_ord: number;
  education_ord: number;
  age_ord: number;
  is_female: number;
  has_disability: number;
  reg_days_before_start: number;
  late_ratio: number;
  activity_entropy: number;
  clicks_trend_slope: number;
}

interface PredictionResult {
  id: string;
  risk_probability: number;
  risk_level: "low" | "medium" | "high";
  risk_signals: { label: string; severity: string; detail: string }[];
}

function num(r: Record<string, unknown>, ...keys: string[]): number {
  for (const k of keys) {
    if (r[k] !== undefined && r[k] !== null && r[k] !== "") return Number(r[k]);
  }
  return 0;
}

export function BatchInference() {
  const [rows, setRows] = useState<ParsedRow[]>([]);
  const [results, setResults] = useState<PredictionResult[]>([]);
  const [dragging, setDragging] = useState(false);
  const [fileName, setFileName] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const parseFile = useCallback((file: File) => {
    setFileName(file.name);
    setResults([]);
    const reader = new FileReader();
    reader.onload = (e) => {
      const data = new Uint8Array(e.target?.result as ArrayBuffer);
      const wb = XLSX.read(data, { type: "array" });
      const sheet = wb.Sheets[wb.SheetNames[0]];
      const json = XLSX.utils.sheet_to_json<Record<string, unknown>>(sheet);

      const parsed: ParsedRow[] = json.slice(0, 50).map((r, i) => ({
        id: String(r["id_student"] ?? r["id"] ?? `STU-${i + 1}`),
        module: String(r["code_module"] ?? r["module"] ?? "—"),
        total_clicks: num(r, "total_clicks", "totalClicks"),
        total_sessions: num(r, "total_sessions", "totalSessions"),
        n_submissions: num(r, "n_submissions", "nSubmissions"),
        mean_score: num(r, "mean_score", "meanScore"),
        num_of_prev_attempts: num(r, "num_of_prev_attempts", "prevAttempts"),
        studied_credits: num(r, "studied_credits", "studiedCredits"),
        imd_band_ord: num(r, "imd_band_ord"),
        education_ord: num(r, "education_ord"),
        age_ord: num(r, "age_ord"),
        is_female: num(r, "is_female"),
        has_disability: num(r, "has_disability"),
        reg_days_before_start: num(r, "reg_days_before_start"),
        late_ratio: num(r, "late_ratio", "lateRatio"),
        activity_entropy: num(r, "activity_entropy"),
        clicks_trend_slope: num(r, "clicks_trend_slope"),
      }));
      setRows(parsed);
    };
    reader.readAsArrayBuffer(file);
  }, []);

  async function runPrediction() {
    setLoading(true);
    try {
      const res = await fetch("/api/inference", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ students: rows }),
      });
      const data = await res.json();
      if (data.success) {
        setResults(data.results);
      }
    } finally {
      setLoading(false);
    }
  }

  function clearData() {
    setRows([]);
    setResults([]);
    setFileName(null);
    if (fileRef.current) fileRef.current.value = "";
  }

  const riskBadgeVariant = (level: string) => {
    if (level === "high") return "destructive" as const;
    if (level === "medium") return "secondary" as const;
    return "outline" as const;
  };

  const riskLabel = (level: string) => {
    if (level === "high") return "Yüksek";
    if (level === "medium") return "Orta";
    return "Düşük";
  };

  return (
    <div className="space-y-4">
      {/* Drop Zone */}
      <Card
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); const f = e.dataTransfer.files[0]; if (f) parseFile(f); }}
        className={cn(
          "flex cursor-pointer flex-col items-center justify-center gap-3 border-2 border-dashed p-10 text-center transition-colors",
          dragging ? "border-primary bg-primary/5" : "hover:border-primary/50",
        )}
        onClick={() => fileRef.current?.click()}
      >
        <FileSpreadsheet className="h-10 w-10 text-muted-foreground" />
        <div>
          <p className="font-medium">Excel veya CSV dosyanızı sürükleyip bırakın</p>
          <p className="text-sm text-muted-foreground">veya tıklayarak dosya seçin — maks. 50 satır</p>
        </div>
        <input ref={fileRef} type="file" accept=".xlsx,.xls,.csv" onChange={(e) => { const f = e.target.files?.[0]; if (f) parseFile(f); }} className="hidden" />
      </Card>

      {/* Actions */}
      {rows.length > 0 && (
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <FileSpreadsheet className="h-4 w-4" />
            <span>{fileName} — <span className="font-semibold text-foreground">{rows.length}</span> satır</span>
          </div>
          <div className="flex gap-2">
            {results.length === 0 && (
              <Button onClick={runPrediction} disabled={loading}>
                {loading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Play className="mr-2 h-4 w-4" />}
                Model Çalıştır
              </Button>
            )}
            <Button variant="outline" onClick={clearData}>
              <X className="mr-2 h-4 w-4" />
              Temizle
            </Button>
          </div>
        </div>
      )}

      {/* Loading Skeleton */}
      {loading && (
        <Card>
          <CardContent className="space-y-3 p-6">
            {Array.from({ length: 5 }).map((_, i) => (
              <Skeleton key={i} className="h-10 w-full" />
            ))}
          </CardContent>
        </Card>
      )}

      {/* Results Table */}
      {!loading && rows.length > 0 && (
        <Card>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>ID</TableHead>
                  <TableHead>Modül</TableHead>
                  <TableHead className="text-right">Tıklama</TableHead>
                  <TableHead className="text-right">Oturum</TableHead>
                  <TableHead className="text-right">Teslim</TableHead>
                  <TableHead className="text-right">Ort. Puan</TableHead>
                  {results.length > 0 && (
                    <>
                      <TableHead className="text-right">Olasılık</TableHead>
                      <TableHead className="text-center">Risk</TableHead>
                    </>
                  )}
                </TableRow>
              </TableHeader>
              <TableBody>
                {rows.map((r, i) => {
                  const pred = results[i];
                  return (
                    <TableRow key={i}>
                      <TableCell className="font-medium">{r.id}</TableCell>
                      <TableCell>{r.module}</TableCell>
                      <TableCell className="text-right font-mono">{r.total_clicks.toLocaleString("tr-TR")}</TableCell>
                      <TableCell className="text-right font-mono">{r.total_sessions}</TableCell>
                      <TableCell className="text-right font-mono">{r.n_submissions}</TableCell>
                      <TableCell className="text-right font-mono">{r.mean_score.toFixed(0)}</TableCell>
                      {pred && (
                        <>
                          <TableCell className="text-right font-mono font-semibold">
                            %{(pred.risk_probability * 100).toFixed(1)}
                          </TableCell>
                          <TableCell className="text-center">
                            <Badge variant={riskBadgeVariant(pred.risk_level)}>
                              {riskLabel(pred.risk_level)}
                            </Badge>
                          </TableCell>
                        </>
                      )}
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      {results.length > 0 && (
        <p className="text-xs text-muted-foreground">
          Simülasyon — Tahminler kural tabanlı simülasyondur, gerçek model çıkarımı için Python backend gereklidir.
        </p>
      )}
    </div>
  );
}
