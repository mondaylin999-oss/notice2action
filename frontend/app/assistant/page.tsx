"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { DemoBanner } from "@/components/DemoBanner";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { api } from "@/lib/api";
import type { DocumentItem } from "@/types";

export default function AssistantPage() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);

  useEffect(() => {
    api<DocumentItem[]>("/api/documents").then(setDocuments);
  }, []);

  const ready = documents.filter((item) => item.processing_status === "completed");

  return (
    <AppShell>
      <div className="space-y-6">
        <PageHeader
          title="AI Assistant"
          lead="Ask grounded questions about a specific document. Answers include page citations."
        />
        <DemoBanner />
        {ready.length === 0 ? (
          <EmptyState title="No analyzed documents" body="Upload and analyze a document before starting a conversation." />
        ) : (
          <div className="grid gap-4 md:grid-cols-2">
            {ready.map((item) => (
              <Link key={item.id} href={`/documents/${item.id}`} className="card p-5 transition hover:-translate-y-0.5">
                <div className="font-semibold">{item.title}</div>
                <div className="mt-2 text-sm text-[var(--muted)]">Open document chat</div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
