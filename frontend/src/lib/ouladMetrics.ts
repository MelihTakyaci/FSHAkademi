export interface CutoffMetrics {
  cutoff: string;
  cutoffDay: number;
  rocAuc: number;
  recall: number;
  precision: number;
  f1: number;
  prAuc: number;
  macroF1: number;
  balancedAcc: number;
  accuracy: number;
  threshold: number;
  tp: number;
  fp: number;
  fn: number;
  tn: number;
}

export const cutoffMetrics: CutoffMetrics[] = [
  {
    cutoff: "Gün 7",
    cutoffDay: 7,
    rocAuc: 0.784,
    recall: 0.861,
    precision: 0.648,
    f1: 0.739,
    prAuc: 0.812,
    macroF1: 0.661,
    balancedAcc: 0.668,
    accuracy: 0.679,
    threshold: 0.365,
    tp: 2965,
    fp: 1614,
    fn: 477,
    tn: 1463,
  },
  {
    cutoff: "Gün 14",
    cutoffDay: 14,
    rocAuc: 0.800,
    recall: 0.845,
    precision: 0.674,
    f1: 0.750,
    prAuc: 0.833,
    macroF1: 0.692,
    balancedAcc: 0.694,
    accuracy: 0.703,
    threshold: 0.375,
    tp: 2909,
    fp: 1405,
    fn: 533,
    tn: 1672,
  },
  {
    cutoff: "Gün 30",
    cutoffDay: 30,
    rocAuc: 0.858,
    recall: 0.818,
    precision: 0.754,
    f1: 0.784,
    prAuc: 0.888,
    macroF1: 0.760,
    balancedAcc: 0.760,
    accuracy: 0.763,
    threshold: 0.41,
    tp: 2814,
    fp: 918,
    fn: 628,
    tn: 2159,
  },
  {
    cutoff: "Gün 60",
    cutoffDay: 60,
    rocAuc: 0.902,
    recall: 0.831,
    precision: 0.826,
    f1: 0.829,
    prAuc: 0.926,
    macroF1: 0.818,
    balancedAcc: 0.818,
    accuracy: 0.818,
    threshold: 0.415,
    tp: 2860,
    fp: 602,
    fn: 582,
    tn: 2475,
  },
];

export const allModelsMetrics = [
  { cutoff: "Gün 7", model: "Dummy", rocAuc: 0.5, recall: 0.53, f1: 0.529, prAuc: 0.528 },
  { cutoff: "Gün 7", model: "LogReg", rocAuc: 0.762, recall: 0.709, f1: 0.715, prAuc: 0.784 },
  { cutoff: "Gün 7", model: "RF", rocAuc: 0.771, recall: 0.691, f1: 0.708, prAuc: 0.800 },
  { cutoff: "Gün 7", model: "XGB Default", rocAuc: 0.765, recall: 0.704, f1: 0.709, prAuc: 0.796 },
  { cutoff: "Gün 7", model: "XGB Tuned", rocAuc: 0.784, recall: 0.861, f1: 0.739, prAuc: 0.812 },
  { cutoff: "Gün 14", model: "Dummy", rocAuc: 0.5, recall: 0.53, f1: 0.529, prAuc: 0.528 },
  { cutoff: "Gün 14", model: "LogReg", rocAuc: 0.779, recall: 0.716, f1: 0.719, prAuc: 0.808 },
  { cutoff: "Gün 14", model: "RF", rocAuc: 0.794, recall: 0.699, f1: 0.724, prAuc: 0.827 },
  { cutoff: "Gün 14", model: "XGB Default", rocAuc: 0.784, recall: 0.701, f1: 0.717, prAuc: 0.821 },
  { cutoff: "Gün 14", model: "XGB Tuned", rocAuc: 0.800, recall: 0.845, f1: 0.750, prAuc: 0.833 },
  { cutoff: "Gün 30", model: "Dummy", rocAuc: 0.5, recall: 0.53, f1: 0.529, prAuc: 0.528 },
  { cutoff: "Gün 30", model: "LogReg", rocAuc: 0.820, recall: 0.745, f1: 0.751, prAuc: 0.852 },
  { cutoff: "Gün 30", model: "RF", rocAuc: 0.853, recall: 0.730, f1: 0.767, prAuc: 0.885 },
  { cutoff: "Gün 30", model: "XGB Default", rocAuc: 0.852, recall: 0.748, f1: 0.772, prAuc: 0.884 },
  { cutoff: "Gün 30", model: "XGB Tuned", rocAuc: 0.858, recall: 0.818, f1: 0.784, prAuc: 0.888 },
  { cutoff: "Gün 60", model: "Dummy", rocAuc: 0.5, recall: 0.53, f1: 0.529, prAuc: 0.528 },
  { cutoff: "Gün 60", model: "LogReg", rocAuc: 0.876, recall: 0.764, f1: 0.799, prAuc: 0.904 },
  { cutoff: "Gün 60", model: "RF", rocAuc: 0.900, recall: 0.778, f1: 0.820, prAuc: 0.924 },
  { cutoff: "Gün 60", model: "XGB Default", rocAuc: 0.893, recall: 0.786, f1: 0.816, prAuc: 0.920 },
  { cutoff: "Gün 60", model: "XGB Tuned", rocAuc: 0.902, recall: 0.831, f1: 0.829, prAuc: 0.926 },
];

export const datasetStats = {
  studentRecords: 32593,
  vleInteractions: 10655280,
  assessmentRecords: 173912,
  modules: 7,
  presentations: 4,
  cutoffs: 4,
  atRiskRatio: 0.528,
};

export const championModel = {
  name: "XGBoost (Tuned)",
  cutoff: "Gün 30",
  cutoffDay: 30,
  rocAuc: 0.858,
  prAuc: 0.888,
  recall: 0.818,
  f1: 0.784,
  precision: 0.754,
  threshold: 0.41,
};
