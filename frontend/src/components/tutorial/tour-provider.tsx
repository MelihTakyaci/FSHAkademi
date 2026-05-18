"use client";

import {
  createContext,
  useContext,
  useState,
  useCallback,
  useEffect,
  useRef,
  type ReactNode,
} from "react";
import { usePathname, useRouter } from "next/navigation";
import {
  ChevronLeft,
  ChevronRight,
  X,
  GraduationCap,
  BarChart3,
  Brain,
  BookOpen,
  Sparkles,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export interface TourStep {
  title: string;
  content: string;
  page: string;
  selector?: string;
  icon?: ReactNode;
  position?: "top" | "bottom" | "left" | "right" | "center";
}

const TOUR_STEPS: TourStep[] = [
  {
    title: "OULAD Erken Uyari Sistemine Hos Geldiniz!",
    content:
      "Bu rehber sizi sistemin temel ozelliklerinde adim adim yonlendirecek. Her sayfanin ne ise yaradigini ve nasil kullanilacagini ogreneceksiniz.",
    page: "/",
    icon: <Sparkles className="h-5 w-5" />,
    position: "center",
  },
  {
    title: "Genel Bakis Sayfasi",
    content:
      "Bu sayfa projenin ozet bilgilerini sunar: veri seti istatistikleri, sampiyon model metrikleri ve zaman kesitleri ozeti. Sisteme ilk bakisiniz icin idealdir.",
    page: "/",
    selector: "[data-tour='hero']",
    icon: <GraduationCap className="h-5 w-5" />,
    position: "bottom",
  },
  {
    title: "Veri Seti Istatistikleri",
    content:
      "OULAD veri seti 32.593 ogrenci-ders kaydi, 10.6M+ VLE etkilesimi ve 173K+ degerlendirme icermektedir. 7 modul ve 4 donemlik veri ile calisilmistir.",
    page: "/",
    selector: "[data-tour='dataset-stats']",
    icon: <GraduationCap className="h-5 w-5" />,
    position: "bottom",
  },
  {
    title: "Sampiyon Model",
    content:
      "XGBoost (Tuned) modeli Gun 30 kesitinde en iyi maliyet-fayda dengesini sunar: AUC=0.858, Recall=%81.8. Optuna TPE ile 80 deneme uzerinden optimize edilmistir.",
    page: "/",
    selector: "[data-tour='champion-model']",
    icon: <GraduationCap className="h-5 w-5" />,
    position: "bottom",
  },
  {
    title: "Performans Karsilastirmasi",
    content:
      "Bu sayfada 4 zaman kesitindeki metrik evrimini, 5 modelin karsilastirmasini ve karisiklik matrislerini inceleyebilirsiniz. Filtreleme butonlariyla farkli metriklere odaklanin.",
    page: "/performance",
    icon: <BarChart3 className="h-5 w-5" />,
    position: "center",
  },
  {
    title: "Metrik Evrimi Grafikleri",
    content:
      "Ust kisimda ROC-AUC, PR-AUC, Recall ve F1 metriklerinin 4 zaman kesiti boyunca degisimini gorsellestirebilirsiniz. Cizgiler uzerine gelip detay alabilirsiniz.",
    page: "/performance",
    selector: "[data-tour='metric-charts']",
    icon: <BarChart3 className="h-5 w-5" />,
    position: "bottom",
  },
  {
    title: "Model Karsilastirmasi",
    content:
      "Zaman kesiti ve metrik butonlarini kullanarak 5 modelin performansini yan yana karsilastirabilirsiniz. XGBoost Tuned her kesitte liderdedir.",
    page: "/performance",
    selector: "[data-tour='model-comparison']",
    icon: <BarChart3 className="h-5 w-5" />,
    position: "top",
  },
  {
    title: "Risk Tahmini Sayfasi",
    content:
      "Bu sayfada iki farkli yontemle risk tahmini yapabilirsiniz: Excel/CSV dosyasi yukleyerek toplu test veya form doldurarak bireysel tahmin.",
    page: "/inference",
    icon: <Brain className="h-5 w-5" />,
    position: "center",
  },
  {
    title: "Ornek Ogrenci Profilleri",
    content:
      "Hazir ornek ogrenci profilleri ile sistemi hizlica test edin. Yuksek risk, orta risk ve dusuk risk profillerine tiklayarak aninda tahmin sonucu alin.",
    page: "/inference",
    selector: "[data-tour='sample-predictions']",
    icon: <Brain className="h-5 w-5" />,
    position: "bottom",
  },
  {
    title: "Toplu ve Bireysel Tahmin",
    content:
      "Toplu Test sekmesinde Excel/CSV yukleyerek 50 ogrenciye kadar ayni anda tahmin yapabilirsiniz. Bireysel Tahmin sekmesinde ise tek ogrenci icin form doldurun.",
    page: "/inference",
    selector: "[data-tour='inference-tabs']",
    icon: <Brain className="h-5 w-5" />,
    position: "top",
  },
  {
    title: "Metodoloji Sayfasi",
    content:
      "Arastirmanin teknik detaylarini burada bulabilirsiniz: veri seti, hedef tanimi, zaman kesiti tasarimi, sizinti kontrolu, model secimi ve sinirlamalar.",
    page: "/methodology",
    icon: <BookOpen className="h-5 w-5" />,
    position: "center",
  },
  {
    title: "Rehber Tamamlandi!",
    content:
      "Artik sistemi kullanmaya hazirsiniz. Istediginiz zaman sag ustteki \"?\" butonuna tiklayarak rehberi tekrar baslata bilirsiniz. Iyi kesfetmeler!",
    page: "/methodology",
    icon: <Sparkles className="h-5 w-5" />,
    position: "center",
  },
];

interface TourContextValue {
  isActive: boolean;
  currentStep: number;
  totalSteps: number;
  step: TourStep | null;
  startTour: () => void;
  endTour: () => void;
  nextStep: () => void;
  prevStep: () => void;
  goToStep: (n: number) => void;
}

const TourContext = createContext<TourContextValue | null>(null);

export function useTour() {
  const ctx = useContext(TourContext);
  if (!ctx) throw new Error("useTour must be inside TourProvider");
  return ctx;
}

const STORAGE_KEY = "oulad-ews-tour-completed";

export function TourProvider({ children }: { children: ReactNode }) {
  const [isActive, setIsActive] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [showWelcome, setShowWelcome] = useState(false);
  const router = useRouter();
  const pathname = usePathname();
  const highlightRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const done = localStorage.getItem(STORAGE_KEY);
    if (!done) {
      const timer = setTimeout(() => setShowWelcome(true), 1500);
      return () => clearTimeout(timer);
    }
  }, []);

  const step = isActive ? TOUR_STEPS[currentStep] ?? null : null;

  const navigateIfNeeded = useCallback(
    (stepIdx: number) => {
      const target = TOUR_STEPS[stepIdx];
      if (target && target.page !== pathname) {
        router.push(target.page);
      }
    },
    [pathname, router],
  );

  const startTour = useCallback(() => {
    setShowWelcome(false);
    setCurrentStep(0);
    setIsActive(true);
    navigateIfNeeded(0);
  }, [navigateIfNeeded]);

  const endTour = useCallback(() => {
    setIsActive(false);
    setCurrentStep(0);
    localStorage.setItem(STORAGE_KEY, "true");
  }, []);

  const nextStep = useCallback(() => {
    if (currentStep < TOUR_STEPS.length - 1) {
      const next = currentStep + 1;
      setCurrentStep(next);
      navigateIfNeeded(next);
    } else {
      endTour();
    }
  }, [currentStep, navigateIfNeeded, endTour]);

  const prevStep = useCallback(() => {
    if (currentStep > 0) {
      const prev = currentStep - 1;
      setCurrentStep(prev);
      navigateIfNeeded(prev);
    }
  }, [currentStep, navigateIfNeeded]);

  const goToStep = useCallback(
    (n: number) => {
      if (n >= 0 && n < TOUR_STEPS.length) {
        setCurrentStep(n);
        navigateIfNeeded(n);
      }
    },
    [navigateIfNeeded],
  );

  useEffect(() => {
    if (!isActive || !step?.selector) return;
    const timer = setTimeout(() => {
      const el = document.querySelector(step.selector!);
      if (el) {
        el.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [isActive, step, pathname]);

  const value: TourContextValue = {
    isActive,
    currentStep,
    totalSteps: TOUR_STEPS.length,
    step,
    startTour,
    endTour,
    nextStep,
    prevStep,
    goToStep,
  };

  return (
    <TourContext.Provider value={value}>
      {children}

      {/* Welcome prompt for first-time visitors */}
      {showWelcome && !isActive && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/50 backdrop-blur-sm animate-in fade-in-0 duration-300">
          <div className="mx-4 w-full max-w-md rounded-xl border bg-card p-6 shadow-2xl animate-in zoom-in-95 duration-300">
            <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-primary/10 text-primary">
              <GraduationCap className="h-6 w-6" />
            </div>
            <h2 className="mb-2 text-xl font-bold">Hos Geldiniz!</h2>
            <p className="mb-6 text-sm text-muted-foreground leading-relaxed">
              OULAD Erken Uyari Sistemi&apos;ni ilk kez ziyaret ediyorsunuz.
              Interaktif rehber ile sistemi adim adim kesfetmek ister misiniz?
            </p>
            <div className="flex gap-2">
              <Button onClick={startTour} className="flex-1">
                <Sparkles className="mr-2 h-4 w-4" />
                Rehberi Baslat
              </Button>
              <Button
                variant="outline"
                onClick={() => {
                  setShowWelcome(false);
                  localStorage.setItem(STORAGE_KEY, "true");
                }}
              >
                Kapat
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Active tour overlay */}
      {isActive && step && <TourOverlay step={step} ref={highlightRef} />}
    </TourContext.Provider>
  );
}

interface TourOverlayProps {
  step: TourStep;
}

import { forwardRef } from "react";

const TourOverlay = forwardRef<HTMLDivElement, TourOverlayProps>(
  function TourOverlay({ step }, ref) {
    const { currentStep, totalSteps, nextStep, prevStep, endTour } = useTour();
    const [targetRect, setTargetRect] = useState<DOMRect | null>(null);
    const pathname = usePathname();

    const selector = step.selector;
    const targetRectRef = useRef<DOMRect | null>(null);

    useEffect(() => {
      if (!selector) {
        targetRectRef.current = null;
        return;
      }
      const find = () => {
        const el = document.querySelector(selector);
        const rect = el ? el.getBoundingClientRect() : null;
        targetRectRef.current = rect;
        setTargetRect(rect);
      };
      const timer = setTimeout(find, 400);
      window.addEventListener("resize", find);
      window.addEventListener("scroll", find);
      return () => {
        clearTimeout(timer);
        window.removeEventListener("resize", find);
        window.removeEventListener("scroll", find);
      };
    }, [selector, pathname, currentStep]);

    const isCenter = !step.selector || !targetRect;
    const isLast = currentStep === totalSteps - 1;
    const progress = ((currentStep + 1) / totalSteps) * 100;

    let popupStyle: React.CSSProperties = {};
    if (!isCenter && targetRect) {
      const pad = 16;
      const pos = step.position ?? "bottom";
      if (pos === "bottom") {
        popupStyle = {
          position: "fixed",
          top: targetRect.bottom + pad,
          left: Math.max(16, targetRect.left + targetRect.width / 2 - 180),
        };
      } else if (pos === "top") {
        popupStyle = {
          position: "fixed",
          bottom: window.innerHeight - targetRect.top + pad,
          left: Math.max(16, targetRect.left + targetRect.width / 2 - 180),
        };
      } else {
        popupStyle = {
          position: "fixed",
          top: targetRect.top + targetRect.height / 2 - 80,
          left: targetRect.right + pad,
        };
      }
    }

    return (
      <div className="fixed inset-0 z-[100]" ref={ref}>
        {/* Dimmed overlay with cutout */}
        {isCenter ? (
          <div className="absolute inset-0 bg-black/60 backdrop-blur-[2px]" />
        ) : targetRect ? (
          <svg className="absolute inset-0 h-full w-full">
            <defs>
              <mask id="tour-mask">
                <rect width="100%" height="100%" fill="white" />
                <rect
                  x={targetRect.left - 8}
                  y={targetRect.top - 8}
                  width={targetRect.width + 16}
                  height={targetRect.height + 16}
                  rx="12"
                  fill="black"
                />
              </mask>
            </defs>
            <rect
              width="100%"
              height="100%"
              fill="rgba(0,0,0,0.6)"
              mask="url(#tour-mask)"
            />
            <rect
              x={targetRect.left - 8}
              y={targetRect.top - 8}
              width={targetRect.width + 16}
              height={targetRect.height + 16}
              rx="12"
              fill="none"
              stroke="var(--primary)"
              strokeWidth="2"
              className="animate-pulse"
            />
          </svg>
        ) : (
          <div className="absolute inset-0 bg-black/60" />
        )}

        {/* Tooltip card */}
        <div
          className={cn(
            "z-[101] w-[360px] max-w-[calc(100vw-32px)] rounded-xl border bg-card p-5 shadow-2xl",
            "animate-in fade-in-0 slide-in-from-bottom-4 duration-300",
            isCenter &&
              "fixed left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2",
          )}
          style={isCenter ? {} : popupStyle}
        >
          {/* Progress bar */}
          <div className="mb-4 h-1 w-full overflow-hidden rounded-full bg-muted">
            <div
              className="h-full rounded-full bg-primary transition-all duration-500"
              style={{ width: `${progress}%` }}
            />
          </div>

          {/* Header */}
          <div className="mb-3 flex items-start gap-3">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary">
              {step.icon}
            </div>
            <div className="min-w-0">
              <h3 className="font-semibold leading-tight">{step.title}</h3>
              <p className="mt-0.5 text-xs text-muted-foreground">
                Adim {currentStep + 1} / {totalSteps}
              </p>
            </div>
            <button
              onClick={endTour}
              className="ml-auto -mr-1 -mt-1 rounded-md p-1 text-muted-foreground hover:bg-muted hover:text-foreground"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          {/* Content */}
          <p className="mb-4 text-sm leading-relaxed text-muted-foreground">
            {step.content}
          </p>

          {/* Step dots */}
          <div className="mb-4 flex justify-center gap-1">
            {TOUR_STEPS.map((_, i) => (
              <div
                key={i}
                className={cn(
                  "h-1.5 rounded-full transition-all duration-300",
                  i === currentStep
                    ? "w-4 bg-primary"
                    : i < currentStep
                      ? "w-1.5 bg-primary/40"
                      : "w-1.5 bg-muted-foreground/20",
                )}
              />
            ))}
          </div>

          {/* Navigation */}
          <div className="flex items-center gap-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={prevStep}
              disabled={currentStep === 0}
              className="gap-1"
            >
              <ChevronLeft className="h-4 w-4" />
              Geri
            </Button>
            <div className="flex-1" />
            <Button
              variant="ghost"
              size="sm"
              onClick={endTour}
              className="text-muted-foreground"
            >
              Atla
            </Button>
            <Button size="sm" onClick={nextStep} className="gap-1">
              {isLast ? "Bitir" : "Ileri"}
              {!isLast && <ChevronRight className="h-4 w-4" />}
            </Button>
          </div>
        </div>
      </div>
    );
  },
);
