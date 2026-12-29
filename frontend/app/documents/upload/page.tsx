"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { DemoBanner } from "@/components/DemoBanner";
import { UploadDropzone } from "@/components/UploadDropzone";
import { api } from "@/lib/api";
import type { DocumentItem } from "@/types";

const PIPELINE = [
  "uploaded",
  "extracting",
  "classifying",
  "analyzing",
  "extracting_information",
  "generating_actions",
  "completed",
];

export default function UploadPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [progress, setProgress] = useState(0);
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [samples, setSamples] = useState<{ filename: string; available: boolean }[]>([]);

  useEffect(() => {
    api<{ filename: string; available: boolean }[]>("/api/samples").then(setSamples).catch(() => setSamples([]));
  }, []);

  useEffect(() => {
    if (documents.length === 0) return;
    const timer = setInterval(async () => {
      const updated = await Promise.all(documents.map((item) => api<DocumentItem>(`/api/documents/${item.id}`)));
      setDocuments(updated);
      if (updated.every((item) => item.processing_status === "completed" || item.processing_status === "failed")) {
        clearInterval(timer);
      }
    }, 1200);
    return () => clearInterval(timer);
  }, [documents]);

  const upload = async (files: File[]) => {
    setError("");
    const invalid = files.find((file) => !/\.(pdf|docx|png|jpe?g)$/i.test(file.name));
    if (invalid) {
      setError("Unsupported file type. Upload PDF, DOCX, PNG, or JPG.");
      return;
    }
    const oversized = files.find((file) => file.size > 20 * 1024 * 1024);
    if (oversized) {
      setError("Each file must be 20 MB or smaller.");
      return;
    }
    const form = new FormData();
    files.forEach((file) => form.append("files", file));
    setProgress(35);
    try {
      const created = await api<DocumentItem[]>("/api/documents/upload", { method: "POST", body: form });
      setProgress(100);
      setDocuments(created);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
      setProgress(0);
    }
  };

  const importSample = async (filename: string) => {
    setError("");
    try {
      const created = await api<DocumentItem>(`/api/samples/${filename}`, { method: "POST" });
      setDocuments([created]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to import sample");
    }
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-semibold">Upload documents</h1>
          <p className="mt-2 text-[var(--muted)]">Processing states come from the backend pipeline, not a fake timer.</p>
        </div>
        <DemoBanner />
        <UploadDropzone onFiles={(files) => void upload(files)} />
        {progress > 0 && (
          <div className="h-2 overflow-hidden rounded-full bg-white/8">
            <div className="h-full bg-violet-400" style={{ width: `${progress}%` }} />
          </div>
        )}
        {error && <p className="text-rose-300">{error}</p>}
        <section className="card p-5">
          <h2 className="text-lg font-semibold">Sample documents</h2>
          <p className="mt-2 text-sm text-[var(--muted)]">Use these to explore demo analysis without preparing a file.</p>
          <div className="mt-4 flex flex-wrap gap-2">
            {samples.map((sample) => (
              <button
                key={sample.filename}
                className="btn btn-secondary"
                disabled={!sample.available}
                onClick={() => void importSample(sample.filename)}
              >
                {sample.filename}
              </button>
            ))}
          </div>
        </section>
        {documents.map((document) => (
          <section key={document.id} className="card p-5">
            <div className="flex items-center justify-between">
              <h2 className="font-semibold">{document.original_filename}</h2>
              <span className="text-sm text-[var(--muted)]">{document.processing_status}</span>
            </div>
            <ol className="mt-4 grid gap-2 md:grid-cols-2">
              {PIPELINE.map((step) => {
                const currentIndex = PIPELINE.indexOf(document.processing_status);
                const stepIndex = PIPELINE.indexOf(step);
                const done = document.processing_status === "completed" || (currentIndex >= 0 && stepIndex <= currentIndex);
                return (
                  <li key={step} className={`rounded-xl px-3 py-2 text-sm ${done ? "bg-violet-500/15" : "bg-white/4"}`}>
                    {step.replaceAll("_", " ")}
                  </li>
                );
              })}
            </ol>
            {document.processing_error && <p className="mt-3 text-sm text-rose-300">{document.processing_error}</p>}
            {document.processing_status === "completed" && (
              <button className="btn btn-primary mt-4" onClick={() => router.push(`/documents/${document.id}`)}>
                Open analysis
              </button>
            )}
          </section>
        ))}
      </div>
    </AppShell>
  );
}
