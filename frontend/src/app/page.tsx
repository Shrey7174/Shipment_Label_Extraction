"use client";

import { useState } from "react";
import BatchUploader from "@/components/features/BatchUploader";
import ResultsBoard from "@/components/features/ResultsBoard";

export default function Dashboard() {
  const [activeBatchId, setActiveBatchId] = useState<number | null>(null);

  return (
    <main className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-5xl mx-auto space-y-8">
        <header className="pb-4 border-b border-gray-200">
          <h1 className="text-3xl font-bold text-gray-900">Prozo Agentic AI</h1>
          <p className="text-gray-500 mt-2">Shipment Label OCR & Extraction</p>
        </header>

        {!activeBatchId ? (
          <BatchUploader onUploadSuccess={(id) => setActiveBatchId(id)} />
        ) : (
          <ResultsBoard batchId={activeBatchId} onReset={() => setActiveBatchId(null)} />
        )}
      </div>
    </main>
  );
}