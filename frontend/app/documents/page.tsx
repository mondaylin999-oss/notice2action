"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { EmptyState } from "@/components/EmptyState";
import { api } from "@/lib/api";
import type { DocumentItem } from "@/types";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [error, setError] = useState("");

  const load = () => {
    api<DocumentItem[]>("/api/documents")
      .then(setDocuments)
      .catch((err) => setError(err instanceof Error ? err.message : "Unable to load documents"));
  };

  useEffect(() => {
    load();
  }, []);

  const remove = async (id: string) => {
    await api(`/api/documents/${id}`, { method: "DELETE" });
    load();
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-semibold">My Documents</h1>
            <p className="mt-2 text-[var(--muted)]">Uploaded notices and their analysis status.</p>
          </div>
          <Link href="/documents/upload" className="btn btn-primary">Upload</Link>
        </div>
        {error && <p className="text-rose-300">{error}</p>}
        {documents.length === 0 ? (
          <EmptyState title="No documents" body="Upload a PDF, DOCX, PNG, or JPG to start analysis." />
        ) : (
          <div className="grid gap-4">
            {documents.map((item) => (
              <div key={item.id} className="card flex flex-col gap-3 p-5 md:flex-row md:items-center md:justify-between">
                <div>
                  <Link href={`/documents/${item.id}`} className="text-lg font-semibold">{item.title}</Link>
                  <div className="mt-1 text-sm text-[var(--muted)]">
                    {item.category} · {item.processing_status} · {item.action_count} actions · {item.analysis_mode} mode
                  </div>
                </div>
                <div className="flex gap-2">
                  <Link href={`/documents/${item.id}`} className="btn btn-secondary">Open</Link>
                  <button className="btn btn-secondary" onClick={() => void remove(item.id)}>Delete</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
