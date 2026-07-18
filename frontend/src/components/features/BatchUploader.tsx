"use client";

import { useState } from "react";
import { uploadBatch } from "@/lib/api";

export default function BatchUploader({ onUploadSuccess }: { onUploadSuccess: (batchId: number) => void }) {
  const [files, setFiles] = useState<File[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setFiles(Array.from(e.target.files));
    }
  };

  const handleUpload = async () => {
    if (files.length === 0) return;
    setIsUploading(true);
    setError(null);
    try {
      const data = await uploadBatch(files);
      onUploadSuccess(data.id);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="p-6 border-2 border-dashed border-gray-300 rounded-lg bg-gray-50 text-center">
      <h2 className="text-xl font-semibold mb-4">Upload Parcel Images</h2>
      <input 
        type="file" 
        multiple 
        accept="image/png, image/jpeg, image/jpg" 
        onChange={handleFileChange}
        className="mb-4 block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
      />
      {error && <p className="text-red-600 mb-4">{error}</p>}
      <button 
        onClick={handleUpload} 
        disabled={isUploading || files.length === 0}
        className="px-6 py-2 bg-blue-600 text-white rounded disabled:bg-gray-400 hover:bg-blue-700 transition"
      >
        {isUploading ? "Uploading..." : `Process ${files.length} Images`}
      </button>
    </div>
  );
}