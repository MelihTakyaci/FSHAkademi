import { Users, MousePointerClick, FileCheck, Clock, Crosshair, AlertTriangle, ShieldCheck, Eye, Ban } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { datasetStats, championModel, cutoffMetrics } from "@/lib/ouladMetrics";

function StatCard({ title, value, subtitle, icon }: { title: string; value: string; subtitle: string; icon: React.ReactNode }) {
  return (
    <Card>
      <CardContent className="flex items-start gap-4 p-5">
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-muted text-muted-foreground">
          {icon}
        </div>
        <div className="min-w-0">
          <p className="text-sm text-muted-foreground">{title}</p>
          <p className="text-2xl font-bold tracking-tight">{value}</p>
          <p className="text-xs text-muted-foreground">{subtitle}</p>
        </div>
      </CardContent>
    </Card>
  );
}

export default function DashboardPage() {
  return (
    <div className="mx-auto max-w-7xl space-y-8 px-4 py-8 sm:px-6">
      {/* Hero */}
      <section className="space-y-3" data-tour="hero">
        <h1 className="text-3xl font-bold tracking-tight">Akademik Erken Uyarı Sistemi</h1>
        <p className="max-w-3xl text-muted-foreground">
          OULAD öğrenme analitiği verileri kullanılarak öğrencilerin akademik risk
          durumunu zaman kesitli makine öğrenmesi modelleriyle tahmin eden erken
          uyarı karar destek prototipi.
        </p>
        <Alert>
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            Bu sistem otomatik karar vermez; riskli öğrenciler için erken destek sinyali üretir.
          </AlertDescription>
        </Alert>
      </section>

      {/* Dataset Stats */}
      <section className="space-y-3" data-tour="dataset-stats">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">Veri Seti: OULAD</h2>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard title="Öğrenci-Ders Kaydı" value={datasetStats.studentRecords.toLocaleString("tr-TR")} subtitle="7 modül, 4 dönem" icon={<Users className="h-5 w-5" />} />
          <StatCard title="VLE Etkileşimi" value="10,6M+" subtitle="Tıklama / sayfa erişimi" icon={<MousePointerClick className="h-5 w-5" />} />
          <StatCard title="Değerlendirme Kaydı" value="173K+" subtitle="TMA + CMA" icon={<FileCheck className="h-5 w-5" />} />
          <StatCard title="Zaman Kesiti" value="4" subtitle="Gün 7, 14, 30, 60" icon={<Clock className="h-5 w-5" />} />
        </div>
      </section>

      {/* Champion Model */}
      <section className="space-y-3" data-tour="champion-model">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">Şampiyon Model</h2>
        <Card className="border-2 border-primary/20">
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <Crosshair className="h-5 w-5 text-primary" />
              <CardTitle>{championModel.name}</CardTitle>
              <Badge variant="secondary">{championModel.cutoff} — Operasyonel Kesit</Badge>
            </div>
            <CardDescription>Optuna TPE ile 80 deneme, 5-Fold Stratified CV üzerinden optimize edilmiş gradient boosting modeli</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
              {[
                { label: "ROC-AUC", value: championModel.rocAuc.toFixed(3), desc: "Ayırt edicilik" },
                { label: "PR-AUC", value: championModel.prAuc.toFixed(3), desc: "Precision-Recall" },
                { label: "Risk Recall", value: `%${(championModel.recall * 100).toFixed(1)}`, desc: "Yakalanan riskli" },
                { label: "Risk F1", value: championModel.f1.toFixed(3), desc: "Hassasiyet-duyarlılık" },
              ].map((m) => (
                <div key={m.label} className="rounded-lg bg-muted/50 p-3">
                  <p className="text-xs text-muted-foreground">{m.label}</p>
                  <p className="text-xl font-bold">{m.value}</p>
                  <p className="text-xs text-muted-foreground">{m.desc}</p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </section>

      {/* Cutoff Table */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">Zaman Kesitleri Özeti</h2>
        <Card>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Kesit</TableHead>
                  <TableHead className="text-right">ROC-AUC</TableHead>
                  <TableHead className="text-right">PR-AUC</TableHead>
                  <TableHead className="text-right">Risk Recall</TableHead>
                  <TableHead className="text-right">Risk F1</TableHead>
                  <TableHead className="text-right">Eşik (θ)</TableHead>
                  <TableHead>Yorum</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {cutoffMetrics.map((m) => (
                  <TableRow key={m.cutoff} className={m.cutoffDay === 30 ? "bg-primary/5" : ""}>
                    <TableCell className="font-medium">
                      {m.cutoff}
                      {m.cutoffDay === 30 && <Badge variant="outline" className="ml-2 text-xs">OPS</Badge>}
                    </TableCell>
                    <TableCell className="text-right font-mono">{m.rocAuc.toFixed(3)}</TableCell>
                    <TableCell className="text-right font-mono">{m.prAuc.toFixed(3)}</TableCell>
                    <TableCell className="text-right font-mono">{(m.recall * 100).toFixed(1)}%</TableCell>
                    <TableCell className="text-right font-mono">{m.f1.toFixed(3)}</TableCell>
                    <TableCell className="text-right font-mono text-muted-foreground">{m.threshold}</TableCell>
                    <TableCell className="text-xs text-muted-foreground">
                      {m.cutoffDay === 7 && "Erken ön-tarama"}
                      {m.cutoffDay === 14 && "Erken sinyal"}
                      {m.cutoffDay === 30 && "En iyi maliyet-fayda"}
                      {m.cutoffDay === 60 && "En yüksek performans"}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </section>

      {/* Limitations */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-muted-foreground">Sınırlamalar ve Etik Notlar</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          {[
            { icon: ShieldCheck, title: "Karar Destek Aracıdır", text: "Bu sistem öğrencilerin akademik kapasitesini ölçmez; davranışsal verilerden risk sinyali üretir. Son karar akademik danışmana aittir." },
            { icon: Eye, title: "Adillik Analizi Gerekli", text: "Cinsiyet, sosyoekonomik durum ve engellilik bazında model adillik metrikleri henüz hesaplanmamıştır." },
            { icon: AlertTriangle, title: "Açıklanabilirlik Eksik", text: "SHAP veya benzeri bireysel tahmin açıklama analizi henüz eklenmemiştir." },
            { icon: Ban, title: "Cezalandırıcı Kullanılamaz", text: "Risk tahmini, öğrenci yeteneği veya potansiyeli ile eşdeğer değildir. Yalnızca proaktif destek amacıyla kullanılmalıdır." },
          ].map((item) => (
            <Card key={item.title}>
              <CardContent className="flex gap-3 p-4">
                <item.icon className="h-5 w-5 shrink-0 text-muted-foreground" />
                <div>
                  <p className="text-sm font-semibold">{item.title}</p>
                  <p className="text-sm text-muted-foreground">{item.text}</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
}
