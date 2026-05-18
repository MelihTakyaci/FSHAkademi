export type RiskLevel = "low" | "medium" | "high";

export function getRiskLevel(probability: number, threshold: number): RiskLevel {
  if (probability >= threshold + 0.15) return "high";
  if (probability >= threshold - 0.10) return "medium";
  return "low";
}

export function getRiskLabel(level: RiskLevel): string {
  switch (level) {
    case "high":
      return "Yüksek Risk";
    case "medium":
      return "Orta Risk";
    case "low":
      return "Düşük Risk";
  }
}

export function getRiskColor(level: RiskLevel): string {
  switch (level) {
    case "high":
      return "text-red-600 dark:text-red-400";
    case "medium":
      return "text-amber-600 dark:text-amber-400";
    case "low":
      return "text-emerald-600 dark:text-emerald-400";
  }
}

export function getRiskBgColor(level: RiskLevel): string {
  switch (level) {
    case "high":
      return "bg-red-50 border-red-200 dark:bg-red-950/30 dark:border-red-800";
    case "medium":
      return "bg-amber-50 border-amber-200 dark:bg-amber-950/30 dark:border-amber-800";
    case "low":
      return "bg-emerald-50 border-emerald-200 dark:bg-emerald-950/30 dark:border-emerald-800";
  }
}

export function getSuggestedAction(level: RiskLevel): string {
  switch (level) {
    case "high":
      return "Ek destek planı değerlendirilebilir. Akademik danışman görüşmesi önerilir.";
    case "medium":
      return "Danışman kontrolü önerilir. Öğrenci ile iletişime geçilebilir.";
    case "low":
      return "Rutin takip yeterli olabilir.";
  }
}

export function getSignals(student: {
  vleActivity: { totalClicks: number; totalSessions: number; clicksTrendSlope: number; preCourseClicks: number; activityEntropy: number };
  assessment: { nSubmissions: number; meanScore: number; nLateSubmissions: number; lateRatio: number };
  demographics: { prevAttempts: number; regDaysBefore: number };
}): { label: string; severity: RiskLevel; detail: string }[] {
  const signals: { label: string; severity: RiskLevel; detail: string }[] = [];

  if (student.vleActivity.totalClicks < 200) {
    signals.push({
      label: "Düşük VLE etkileşimi",
      severity: "high",
      detail: `${student.vleActivity.totalClicks} toplam tıklama`,
    });
  } else if (student.vleActivity.totalClicks < 600) {
    signals.push({
      label: "Ortanın altı VLE etkileşimi",
      severity: "medium",
      detail: `${student.vleActivity.totalClicks} toplam tıklama`,
    });
  }

  if (student.vleActivity.totalSessions < 8) {
    signals.push({
      label: "Düşük aktif gün sayısı",
      severity: "high",
      detail: `${student.vleActivity.totalSessions} aktif gün`,
    });
  }

  if (student.vleActivity.clicksTrendSlope < -5) {
    signals.push({
      label: "Azalan katılım trendi",
      severity: "high",
      detail: `Eğim: ${student.vleActivity.clicksTrendSlope.toFixed(1)}`,
    });
  } else if (student.vleActivity.clicksTrendSlope < 0) {
    signals.push({
      label: "Hafif azalan katılım",
      severity: "medium",
      detail: `Eğim: ${student.vleActivity.clicksTrendSlope.toFixed(1)}`,
    });
  }

  if (student.assessment.nSubmissions === 0) {
    signals.push({
      label: "Değerlendirme teslimi yok",
      severity: "high",
      detail: "Hiçbir ödev teslim edilmemiş",
    });
  } else if (student.assessment.meanScore < 50) {
    signals.push({
      label: "Düşük değerlendirme ortalaması",
      severity: "high",
      detail: `Ortalama: ${student.assessment.meanScore.toFixed(0)} puan`,
    });
  }

  if (student.assessment.lateRatio > 0.5) {
    signals.push({
      label: "Yüksek geç teslim oranı",
      severity: "medium",
      detail: `Geç oran: %${(student.assessment.lateRatio * 100).toFixed(0)}`,
    });
  }

  if (student.demographics.prevAttempts >= 2) {
    signals.push({
      label: "Birden fazla önceki deneme",
      severity: "medium",
      detail: `${student.demographics.prevAttempts} önceki deneme`,
    });
  }

  if (student.vleActivity.preCourseClicks === 0) {
    signals.push({
      label: "Ders öncesi aktivite yok",
      severity: "medium",
      detail: "Kayıt öncesi platforma giriş yapılmamış",
    });
  }

  if (student.demographics.regDaysBefore < 15) {
    signals.push({
      label: "Geç kayıt",
      severity: "medium",
      detail: `Dersten ${student.demographics.regDaysBefore} gün önce kayıt`,
    });
  }

  if (student.vleActivity.activityEntropy < 1.0) {
    signals.push({
      label: "Düşük aktivite çeşitliliği",
      severity: "medium",
      detail: `Entropi: ${student.vleActivity.activityEntropy.toFixed(1)}`,
    });
  }

  return signals;
}

export function formatPercent(value: number): string {
  return `%${(value * 100).toFixed(1)}`;
}
