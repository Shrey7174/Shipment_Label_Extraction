"use client";

import { useEffect, useState } from "react";
import { fetchBatchStatus, getDownloadUrl } from "@/lib/api";

export default function ResultsBoard({ batchId, onReset }: { batchId: number, onReset: () => void }) {
  const [batch, setBatch] = useState<any>(null);

  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const data = await fetchBatchStatus(batchId);
        setBatch(data);
        if (data.status === "COMPLETED" || data.status === "FAILED") {
          clearInterval(interval);
        }
      } catch (error) {
        console.error(error);
        clearInterval(interval);
      }
    }, 3000);

    return () => clearInterval(interval);
  }, [batchId]);

  if (!batch) return <div className="p-4 text-center text-gray-600">Loading batch status...</div>;

  const processedCount = batch.images.filter((img: any) => img.status !== "PENDING" && img.status !== "PROCESSING").length;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center bg-white p-4 shadow rounded-lg border">
        <div>
          <h2 className="text-xl font-bold">Batch #{batch.id} Status: <span className="text-blue-600">{batch.status}</span></h2>
          <p className="text-gray-600">Processed: {processedCount} / {batch.total_images}</p>
        </div>
        <div className="space-x-4">
          <a 
            href={getDownloadUrl(batch.id)} 
            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
            onClick={(e) => batch.status !== "COMPLETED" && e.preventDefault()}
          >
            Download CSV
          </a>
          <button onClick={onReset} className="px-4 py-2 border border-gray-300 rounded hover:bg-gray-100">
            Upload New Batch
          </button>
        </div>
      </div>

      <div className="overflow-x-auto bg-white shadow rounded-lg border">
        <table className="min-w-full text-left text-sm whitespace-nowrap">
          <thead className="bg-gray-100 border-b">
            <tr>
              <th className="px-6 py-3 font-semibold text-gray-900">Filename</th>
              <th className="px-6 py-3 font-semibold text-gray-900">Status</th>
              <th className="px-6 py-3 font-semibold text-gray-900">Confidence</th>
              <th className="px-6 py-3 font-semibold text-gray-900">AWB / Tracking</th>
              <th className="px-6 py-3 font-semibold text-gray-900">Weight</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {batch.images.map((img: any) => (
              <tr key={img.id}>
                <td className="px-6 py-4 truncate max-w-[150px]">{img.filename}</td>
                <td className="px-6 py-4">
                  <span className={`px-2 py-1 rounded text-xs font-medium ${
                    img.status === "SUCCESS" ? "bg-green-100 text-green-800" :
                    img.status.includes("ERROR") || img.status.includes("FAILED") ? "bg-red-100 text-red-800" :
                    img.status === "PROCESSING" ? "bg-yellow-100 text-yellow-800" : "bg-gray-100 text-gray-800"
                  }`}>
                    {img.status}
                  </span>
                </td>
                <td className="px-6 py-4">{img.confidence_score ?? "-"}</td>
                <td className="px-6 py-4">{img.extracted_data?.tracking_number || "-"}</td>
                <td className="px-6 py-4">{img.extracted_data?.weight || "-"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}