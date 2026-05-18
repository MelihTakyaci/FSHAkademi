import { NextRequest, NextResponse } from "next/server";

interface StudentInput {
  id?: string;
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

interface RiskSignal {
  label: string;
  severity: "high" | "medium" | "low";
  detail: string;
}

function simulateXGBoost(s: StudentInput): {
  risk_probability: number;
  risk_signals: RiskSignal[];
} {
  let logit = -0.15;

  if (s.total_clicks < 150) logit += 1.2;
  else if (s.total_clicks < 400) logit += 0.5;
  else if (s.total_clicks < 800) logit += 0.1;
  else logit -= 0.4;

  if (s.total_sessions < 5) logit += 0.8;
  else if (s.total_sessions < 12) logit += 0.2;
  else logit -= 0.2;

  if (s.n_submissions === 0) logit += 1.0;
  else if (s.mean_score < 40) logit += 0.7;
  else if (s.mean_score < 55) logit += 0.3;
  else if (s.mean_score > 70) logit -= 0.4;
  else if (s.mean_score > 85) logit -= 0.6;

  if (s.num_of_prev_attempts >= 2) logit += 0.3;
  if (s.late_ratio > 0.5) logit += 0.35;
  if (s.reg_days_before_start < 14) logit += 0.25;
  if (s.activity_entropy < 1.0) logit += 0.2;
  if (s.clicks_trend_slope < -5) logit += 0.4;
  if (s.education_ord <= 1) logit += 0.15;
  if (s.imd_band_ord <= 2) logit += 0.1;

  const noise = (Math.random() - 0.5) * 0.08;
  const prob = 1 / (1 + Math.exp(-(logit + noise)));
  const risk_probability = Math.max(0.02, Math.min(0.98, prob));

  const signals: RiskSignal[] = [];

  if (s.total_clicks < 150) {
    signals.push({ label: "Çok düşük VLE etkileşimi", severity: "high", detail: `${s.total_clicks} toplam tıklama` });
  } else if (s.total_clicks < 400) {
    signals.push({ label: "Düşük VLE etkileşimi", severity: "medium", detail: `${s.total_clicks} toplam tıklama` });
  }

  if (s.total_sessions < 5) {
    signals.push({ label: "Çok az aktif gün", severity: "high", detail: `${s.total_sessions} aktif gün` });
  }

  if (s.n_submissions === 0) {
    signals.push({ label: "Hiç ödev teslimi yok", severity: "high", detail: "Değerlendirme teslim edilmemiş" });
  } else if (s.mean_score < 40) {
    signals.push({ label: "Düşük değerlendirme puanı", severity: "high", detail: `Ortalama: ${s.mean_score.toFixed(0)}` });
  }

  if (s.clicks_trend_slope < -5) {
    signals.push({ label: "Azalan katılım trendi", severity: "high", detail: `Eğim: ${s.clicks_trend_slope.toFixed(1)}` });
  }

  if (s.late_ratio > 0.5) {
    signals.push({ label: "Yüksek geç teslim oranı", severity: "medium", detail: `%${(s.late_ratio * 100).toFixed(0)} geç` });
  }

  if (s.num_of_prev_attempts >= 2) {
    signals.push({ label: "Çoklu önceki deneme", severity: "medium", detail: `${s.num_of_prev_attempts} deneme` });
  }

  if (s.activity_entropy < 1.0) {
    signals.push({ label: "Düşük aktivite çeşitliliği", severity: "medium", detail: `Entropi: ${s.activity_entropy.toFixed(2)}` });
  }

  if (s.reg_days_before_start < 14) {
    signals.push({ label: "Geç kayıt", severity: "low", detail: `${s.reg_days_before_start} gün önce` });
  }

  return { risk_probability, risk_signals: signals };
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();

    await new Promise((r) => setTimeout(r, 300 + Math.random() * 400));

    if (Array.isArray(body.students)) {
      const results = body.students.map((s: StudentInput, i: number) => {
        const { risk_probability, risk_signals } = simulateXGBoost(s);
        return {
          id: s.id ?? `STU-${i + 1}`,
          risk_probability,
          risk_level:
            risk_probability >= 0.56
              ? "high"
              : risk_probability >= 0.31
                ? "medium"
                : "low",
          risk_signals,
        };
      });

      return NextResponse.json({
        success: true,
        model: "XGBoost (Tuned) — Day 30 Simulation",
        threshold: 0.41,
        count: results.length,
        results,
      });
    }

    const student: StudentInput = body;
    const { risk_probability, risk_signals } = simulateXGBoost(student);

    return NextResponse.json({
      success: true,
      model: "XGBoost (Tuned) — Day 30 Simulation",
      threshold: 0.41,
      result: {
        id: student.id ?? "SINGLE",
        risk_probability,
        risk_level:
          risk_probability >= 0.56
            ? "high"
            : risk_probability >= 0.31
              ? "medium"
              : "low",
        risk_signals,
      },
    });
  } catch {
    return NextResponse.json(
      { success: false, error: "Geçersiz istek verisi" },
      { status: 400 },
    );
  }
}
