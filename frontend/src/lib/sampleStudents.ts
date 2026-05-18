export interface StudentProfile {
  id: string;
  label: string;
  module: string;
  presentation: string;
  cutoffDay: number;
  demographics: {
    gender: string;
    ageGroup: string;
    education: string;
    imdBand: string;
    disability: boolean;
    region: string;
    prevAttempts: number;
    studiedCredits: number;
    regDaysBefore: number;
  };
  vleActivity: {
    totalClicks: number;
    totalSessions: number;
    totalResources: number;
    meanClicksPerDay: number;
    activityEntropy: number;
    clicksTrendSlope: number;
    preCourseClicks: number;
  };
  assessment: {
    nSubmissions: number;
    meanScore: number;
    nLateSubmissions: number;
    lateRatio: number;
  };
  prediction: {
    riskProbability: number;
    threshold: number;
    riskLevel: "low" | "medium" | "high";
  };
}

export const sampleStudents: StudentProfile[] = [
  {
    id: "STU-1024",
    label: "Düşük Riskli Öğrenci",
    module: "BBB",
    presentation: "2014J",
    cutoffDay: 30,
    demographics: {
      gender: "Kadın",
      ageGroup: "0-35",
      education: "A Level veya Dengi",
      imdBand: "60-70%",
      disability: false,
      region: "South East Region",
      prevAttempts: 0,
      studiedCredits: 60,
      regDaysBefore: 120,
    },
    vleActivity: {
      totalClicks: 1842,
      totalSessions: 28,
      totalResources: 45,
      meanClicksPerDay: 65.8,
      activityEntropy: 2.4,
      clicksTrendSlope: 12.5,
      preCourseClicks: 85,
    },
    assessment: {
      nSubmissions: 3,
      meanScore: 78.5,
      nLateSubmissions: 0,
      lateRatio: 0.0,
    },
    prediction: {
      riskProbability: 0.12,
      threshold: 0.41,
      riskLevel: "low",
    },
  },
  {
    id: "STU-2087",
    label: "Orta Riskli Öğrenci",
    module: "FFF",
    presentation: "2013J",
    cutoffDay: 30,
    demographics: {
      gender: "Erkek",
      ageGroup: "0-35",
      education: "A Level'dan Düşük",
      imdBand: "30-40%",
      disability: false,
      region: "North Western Region",
      prevAttempts: 1,
      studiedCredits: 90,
      regDaysBefore: 45,
    },
    vleActivity: {
      totalClicks: 620,
      totalSessions: 15,
      totalResources: 22,
      meanClicksPerDay: 41.3,
      activityEntropy: 1.6,
      clicksTrendSlope: -3.2,
      preCourseClicks: 12,
    },
    assessment: {
      nSubmissions: 2,
      meanScore: 55.0,
      nLateSubmissions: 1,
      lateRatio: 0.5,
    },
    prediction: {
      riskProbability: 0.48,
      threshold: 0.41,
      riskLevel: "medium",
    },
  },
  {
    id: "STU-3156",
    label: "Yüksek Riskli Öğrenci",
    module: "DDD",
    presentation: "2014B",
    cutoffDay: 30,
    demographics: {
      gender: "Erkek",
      ageGroup: "35-55",
      education: "Resmi Nitelik Yok",
      imdBand: "10-20%",
      disability: false,
      region: "Wales",
      prevAttempts: 2,
      studiedCredits: 120,
      regDaysBefore: 10,
    },
    vleActivity: {
      totalClicks: 95,
      totalSessions: 5,
      totalResources: 8,
      meanClicksPerDay: 19.0,
      activityEntropy: 0.8,
      clicksTrendSlope: -8.7,
      preCourseClicks: 0,
    },
    assessment: {
      nSubmissions: 1,
      meanScore: 32.0,
      nLateSubmissions: 1,
      lateRatio: 1.0,
    },
    prediction: {
      riskProbability: 0.87,
      threshold: 0.41,
      riskLevel: "high",
    },
  },
  {
    id: "STU-4203",
    label: "Ayrılma Profili",
    module: "AAA",
    presentation: "2013B",
    cutoffDay: 30,
    demographics: {
      gender: "Kadın",
      ageGroup: "0-35",
      education: "A Level'dan Düşük",
      imdBand: "20-30%",
      disability: true,
      region: "London Region",
      prevAttempts: 1,
      studiedCredits: 60,
      regDaysBefore: 5,
    },
    vleActivity: {
      totalClicks: 18,
      totalSessions: 2,
      totalResources: 3,
      meanClicksPerDay: 9.0,
      activityEntropy: 0.3,
      clicksTrendSlope: -15.2,
      preCourseClicks: 0,
    },
    assessment: {
      nSubmissions: 0,
      meanScore: 0,
      nLateSubmissions: 0,
      lateRatio: 0.0,
    },
    prediction: {
      riskProbability: 0.95,
      threshold: 0.41,
      riskLevel: "high",
    },
  },
];
