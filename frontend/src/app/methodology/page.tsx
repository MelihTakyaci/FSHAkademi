import { Database, Target, Clock, Shield, Cpu, BarChart3, AlertTriangle } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription } from "@/components/ui/alert";

function Section({ icon, title, children }: { icon: React.ReactNode; title: string; children: React.ReactNode }) {
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          {icon}
          {title}
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-3 text-sm leading-relaxed text-muted-foreground">
        {children}
      </CardContent>
    </Card>
  );
}

function CodeBlock({ children }: { children: React.ReactNode }) {
  return (
    <div className="rounded-md bg-muted p-3 font-mono text-xs">
      {children}
    </div>
  );
}

export default function MethodologyPage() {
  return (
    <div className="mx-auto max-w-4xl space-y-6 px-4 py-8 sm:px-6">
      <section className="space-y-1">
        <h1 className="text-3xl font-bold tracking-tight">Yöntem ve Metodoloji</h1>
        <p className="text-muted-foreground">
          OULAD erken uyarı sistemi araştırma metodolojisi ve teknik kararlar
        </p>
      </section>

      <Section icon={<Database className="h-5 w-5" />} title="Veri Seti: OULAD">
        <p>
          Open University Learning Analytics Dataset (OULAD), İngiltere Açık
          Üniversitesi&apos;nin 2013-2014 döneminde 7 farklı modüldeki 32.593
          öğrenci-ders kaydını içermektedir. Veri seti KMi portalından alınmış
          ve üç farklı kaynaktan doğrulanmıştır.
        </p>
        <p>
          Tablolar: <code>student_info</code> (demografik),
          <code> student_vle</code> (10,6M+ tıklama),
          <code> student_assessment</code> (173K+ değerlendirme),
          <code> assessments</code>, <code>vle</code>, <code>courses</code>,
          <code> student_registration</code>.
        </p>
      </Section>

      <Section icon={<Target className="h-5 w-5" />} title="Hedef Tanımı">
        <p>İkili sınıflandırma problemi:</p>
        <CodeBlock>
          <p><span className="text-red-400">at_risk = 1</span> → final_result ∈ &#123;Withdrawn, Fail&#125; → 17.208 (%52,8)</p>
          <p><span className="text-emerald-400">at_risk = 0</span> → final_result ∈ &#123;Pass, Distinction&#125; → 15.385 (%47,2)</p>
        </CodeBlock>
        <p>
          Risk altındaki sınıf hafif çoğunluktadır (%52,8). Ciddi dengesizlik
          oluşturmadığından yeniden örnekleme uygulanmamış, threshold optimizasyonu tercih edilmiştir.
        </p>
      </Section>

      <Section icon={<Clock className="h-5 w-5" />} title="Zaman Kesiti Tasarımı">
        <p>
          Temel soru: &ldquo;Öğrenciyi ne kadar erken tespit edebiliriz?&rdquo;
        </p>
        <div className="space-y-2">
          {[
            { day: "Gün 7", desc: "Ultra-erken. Yalnızca VLE + demografik. Assessment yok (%4,3)." },
            { day: "Gün 14", desc: "Erken sinyal. VLE zenginleşir, assessment sınırlı (%11,9)." },
            { day: "Gün 30", desc: "Operasyonel denge. Assessment devrede (%65,4)." },
            { day: "Gün 60", desc: "En yüksek performans. \"Erken\" avantajı azalır." },
          ].map((item) => (
            <div key={item.day} className="flex gap-3">
              <Badge variant="outline" className="shrink-0">{item.day}</Badge>
              <span>{item.desc}</span>
            </div>
          ))}
        </div>
        <p>
          Her kesitte yalnızca o güne kadar olan veriler kullanılır.
          Cutoff sonrası VLE ve assessment verileri kesin olarak filtrelenir.
        </p>
      </Section>

      <Section icon={<Shield className="h-5 w-5" />} title="Sızıntı (Leakage) Kontrolü">
        <p>
          Temporal leakage, erken uyarı modellerinin en kritik tehdididir.
          Dört kesitte şu kontroller doğrulanmıştır:
        </p>
        <CodeBlock>
          <p>■ VLE filtresi: student_vle.date ≤ cutoff_day</p>
          <p>■ Assessment filtresi: student_assessment.date_submitted ≤ cutoff_day</p>
          <p>■ Hedef sızıntısı: final_result özellik matrisinde YOK</p>
          <p>■ Kayıt silme: date_unregistration düşürülmüş</p>
        </CodeBlock>
        <p className="font-medium text-emerald-500">
          Dört kesitin hiçbirinde leakage tespit edilmemiştir.
        </p>
      </Section>

      <Section icon={<Cpu className="h-5 w-5" />} title="Model Seçimi ve Eğitim">
        <p>Beş model karşılaştırılmıştır:</p>
        <CodeBlock>
          <p>1. Dummy (Stratified) — rastgele taban çizgisi</p>
          <p>2. Logistic Regression — doğrusal taban çizgisi</p>
          <p>3. Random Forest — ağaç topluluğu</p>
          <p>4. XGBoost (Default) — varsayılan gradient boosting</p>
          <p>5. XGBoost (Tuned) — Optuna TPE, 80 deneme, 5-Fold CV</p>
        </CodeBlock>
        <p>
          Eğitim/test: %80/%20 Stratified split (random_state=42).
          Doğrusal modeller için StandardScaler. Ağaç modelleri ham veriyle.
        </p>
        <p>
          XGBoost (Tuned) için OOF tahminleriyle [0.30, 0.70] aralığında
          F1 maksimize eden eşik seçilmiştir. Erken kesitlerde eşik daha
          düşüktür (0.365-0.375).
        </p>
      </Section>

      <Section icon={<BarChart3 className="h-5 w-5" />} title="Metrikler">
        <p>
          Erken uyarı sisteminde accuracy ikincildir. Öncelik sırası:
        </p>
        <div className="space-y-1.5">
          {[
            { n: "01", label: "At-risk Recall", desc: "Kaç riskli öğrenci yakalandı?", variant: "destructive" as const },
            { n: "02", label: "ROC-AUC", desc: "Genel ayırt edicilik", variant: "default" as const },
            { n: "03", label: "PR-AUC", desc: "Pozitif sınıf bazlı performans", variant: "secondary" as const },
            { n: "04", label: "At-risk F1", desc: "Precision-recall dengesi", variant: "outline" as const },
          ].map((m) => (
            <div key={m.n} className="flex items-center gap-2">
              <Badge variant={m.variant} className="w-8 justify-center text-xs">{m.n}</Badge>
              <span className="font-medium text-foreground">{m.label}</span>
              <span className="text-muted-foreground">— {m.desc}</span>
            </div>
          ))}
        </div>
      </Section>

      <Section icon={<AlertTriangle className="h-5 w-5" />} title="Sınırlamalar">
        <div className="space-y-2">
          {[
            "Adillik analizi eksik: Cinsiyet, IMD ve engellilik bazında Equalized Odds / Demographic Parity kontrolü yapılmamıştır.",
            "Açıklanabilirlik eksik: SHAP gibi bireysel tahmin açıklama yöntemleri eklenmemiştir.",
            "Modül genelleme: 7 modülün her birinde model performansı farklı olabilir; modül bazlı test yapılmamıştır.",
            "Temporal validasyon: 2013 eğitim → 2014 test gibi zaman bazlı bölünme henüz uygulanmamıştır.",
            "Güven aralıkları: Bootstrap ile metrik güven aralıkları raporlanmamıştır.",
            "Dış geçerlilik: Sonuçlar yalnızca OULAD bağlamında geçerlidir.",
          ].map((item, i) => (
            <div key={i} className="flex gap-2">
              <span className="shrink-0 text-destructive">■</span>
              <span>{item}</span>
            </div>
          ))}
        </div>
      </Section>

      <Alert>
        <AlertTriangle className="h-4 w-4" />
        <AlertDescription>
          Risk tahmini, öğrenci yeteneği veya potansiyeli ile eşdeğer değildir. Sistem yalnızca proaktif destek amacıyla kullanılmalıdır.
        </AlertDescription>
      </Alert>
    </div>
  );
}
