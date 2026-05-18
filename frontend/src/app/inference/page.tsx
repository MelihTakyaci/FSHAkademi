"use client";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { AlertTriangle } from "lucide-react";
import { BatchInference } from "@/components/inference/batch-inference";
import { RealtimeInference } from "@/components/inference/realtime-inference";
import { SamplePredictions } from "@/components/inference/sample-predictions";
import { Separator } from "@/components/ui/separator";

export default function InferencePage() {
  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6">
      <section className="space-y-1">
        <h1 className="text-3xl font-bold tracking-tight">Risk Tahmini</h1>
        <p className="text-muted-foreground">
          Örnek profiller, toplu Excel/CSV testi veya bireysel form üzerinden erken uyarı tahmin sonuçları
        </p>
      </section>

      <Alert variant="default">
        <AlertTriangle className="h-4 w-4" />
        <AlertDescription>
          Tahminler sunucu taraflı simülasyon modeli ile üretilmektedir. Gerçek model çıkarımı (inference) için Python backend entegrasyonu gereklidir.
        </AlertDescription>
      </Alert>

      {/* Sample Predictions */}
      <SamplePredictions />

      <Separator />

      {/* Tabs for batch/realtime */}
      <div data-tour="inference-tabs">
        <Tabs defaultValue="batch" className="space-y-4">
          <TabsList>
            <TabsTrigger value="batch">Toplu Test (Excel/CSV)</TabsTrigger>
            <TabsTrigger value="realtime">Bireysel Tahmin</TabsTrigger>
          </TabsList>

          <TabsContent value="batch">
            <BatchInference />
          </TabsContent>

          <TabsContent value="realtime">
            <RealtimeInference />
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
