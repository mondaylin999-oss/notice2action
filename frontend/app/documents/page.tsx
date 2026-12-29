"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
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
        <PageHeader
          title="My Documents"
          lead="Uploaded notices and their analysis status."
          actions={<Link href="/documents/upload" className="btn btn-primary">Upload</Link>}
        />
        {error && <p className="text-danger">{error}</p>}
        {documents.length === 0 ? (
          <EmptyState title="No documents" body="Upload a PDF, DOCX, PNG, or JPG to start analysis." />
        ) : (
          <div className="grid gap-4">
            {documents.map((item) => (
              <div key={item.id} className="card flex flex-col gap-4 p-5 md:flex-row md:items-center md:justify-between">
                <div>
                  <Link href={`/documents/${item.id}`} className="text-lg font-semibold">{item.title}</Link>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <span className="chip">{item.category}</span>
                    <span className="chip">{item.processing_status}</span>
                    <span className="chip">{item.analysis_mode} mode</span>
                  </div>
                  <div className="mt-2 text-sm text-[var(--muted)]">{item.action_count} actions</div>
                </div>
                <div className="flex flex-wrap gap-2">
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
