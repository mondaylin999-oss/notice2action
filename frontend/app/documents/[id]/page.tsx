"use client";

import { useParams } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { DemoBanner } from "@/components/DemoBanner";
import { api, downloadFile } from "@/lib/api";
import type { ActionItem, Analysis, ChatMessage, DocumentItem, EligibilityReport } from "@/types";

export default function DocumentDetailPage() {
  const params = useParams<{ id: string }>();
  const [document, setDocument] = useState<DocumentItem | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [actions, setActions] = useState<ActionItem[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [question, setQuestion] = useState("");
  const [error, setError] = useState("");
  const [eligibility, setEligibility] = useState<EligibilityReport | null>(null);

  const load = async () => {
    try {
      const detail = await api<DocumentItem>(`/api/documents/${params.id}`);
      setDocument(detail);
      if (detail.processing_status === "completed") {
        const [analysisData, actionData, history] = await Promise.all([
          api<Analysis>(`/api/documents/${params.id}/analysis`),
          api<ActionItem[]>(`/api/actions?document_id=${params.id}`),
          api<ChatMessage[]>(`/api/documents/${params.id}/chat/history`),
        ]);
        setAnalysis(analysisData);
        setActions(actionData);
        setMessages(history);
        setEligibility(analysisData.eligibility_report || null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load document");
    }
  };

  useEffect(() => {
    void load();
    const timer = setInterval(() => {
      if (document && document.processing_status !== "completed" && document.processing_status !== "failed") {
        void load();
      }
    }, 1500);
    return () => clearInterval(timer);
  }, [params.id, document?.processing_status]);

  const ask = async (event: FormEvent) => {
    event.preventDefault();
    if (!question.trim()) return;
    const answer = await api<ChatMessage>(`/api/documents/${params.id}/chat`, {
      method: "POST",
      body: JSON.stringify({ message: question }),
    });
    setMessages((current) => [...current, { ...answer, role: "assistant" }]);
    setQuestion("");
    const history = await api<ChatMessage[]>(`/api/documents/${params.id}/chat/history`);
    setMessages(history);
  };

  const runEligibility = async () => {
    const report = await api<EligibilityReport>(`/api/documents/${params.id}/eligibility`, {
      method: "POST",
      body: JSON.stringify({}),
    });
    setEligibility(report);
  };

  return (
    <AppShell>
      <div className="space-y-6">
        {error && <p className="text-rose-300">{error}</p>}
        {!document && !error && <p className="text-[var(--muted)]">Loading document...</p>}
        {document && (
          <>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <h1 className="text-3xl font-semibold">{document.title}</h1>
                <p className="mt-2 text-[var(--muted)]">
                  {document.category} · {document.processing_status} · {document.analysis_mode} mode
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                <button className="btn btn-secondary" onClick={() => void downloadFile(`/api/documents/${document.id}/download`, document.original_filename)}>
                  Download original
                </button>
                <button className="btn btn-secondary" onClick={() => void downloadFile(`/api/documents/${document.id}/export/pdf`, `${document.title}.pdf`)}>
                  Export PDF
                </button>
                <button className="btn btn-secondary" onClick={() => void downloadFile(`/api/documents/${document.id}/export/json`, `${document.title}.json`)}>
                  Export JSON
                </button>
              </div>
            </div>
            <DemoBanner />
            {document.processing_status !== "completed" && (
              <div className="card p-5">
                <p>Current pipeline state: {document.processing_status}</p>
                {document.processing_error && <p className="mt-2 text-rose-300">{document.processing_error}</p>}
              </div>
            )}
            {analysis && (
              <>
                <section className="card p-5">
                  <h2 className="text-lg font-semibold">Summary</h2>
                  <p className="mt-3">{analysis.summary}</p>
                  <p className="mt-3 text-sm text-[var(--muted)]">{analysis.detailed_summary}</p>
                  <div className="mt-4 grid gap-3 md:grid-cols-2">
                    <div>
                      <div className="text-sm text-[var(--muted)]">Main purpose</div>
                      <p>{analysis.main_purpose}</p>
                    </div>
                    <div>
                      <div className="text-sm text-[var(--muted)]">Target audience</div>
                      <p>{analysis.target_audience}</p>
                    </div>
                  </div>
                </section>
                <section className="card p-5">
                  <h2 className="text-lg font-semibold">Extracted information</h2>
                  <div className="mt-4 grid gap-3">
                    {Object.entries(analysis.structured_information || {})
                      .filter(([key]) => key !== "raw_text_preview")
                      .map(([key, field]) => (
                        <div key={key} className="rounded-xl bg-white/4 p-3">
                          <div className="text-sm font-medium">{key.replaceAll("_", " ")}</div>
                          <div className="mt-1 text-sm">{field?.value ? JSON.stringify(field.value) : "Not specified"}</div>
                          <div className="mt-1 text-xs text-[var(--muted)]">
                            Page {field?.source_page || "n/a"} · {field?.verification_status || "not_specified"}
                          </div>
                          {field?.evidence && <p className="mt-2 text-xs text-[var(--muted)]">{field.evidence}</p>}
                        </div>
                      ))}
                  </div>
                  {analysis.missing_information && analysis.missing_information.length > 0 && (
                    <p className="mt-4 text-sm text-amber-200">
                      Missing or unclear: {analysis.missing_information.join(", ")}
                    </p>
                  )}
                </section>
                <section className="card p-5">
                  <div className="flex items-center justify-between">
                    <h2 className="text-lg font-semibold">Eligibility analysis</h2>
                    <button className="btn btn-secondary" onClick={() => void runEligibility()}>
                      Re-run
                    </button>
                  </div>
                  {eligibility ? (
                    <div className="mt-3">
                      <p className="font-medium">{eligibility.result}</p>
                      <p className="mt-2 text-sm text-[var(--muted)]">{eligibility.explanation}</p>
                      <p className="mt-2 text-xs text-[var(--muted)]">{eligibility.disclaimer}</p>
                    </div>
                  ) : (
                    <p className="mt-3 text-sm text-[var(--muted)]">No eligibility report yet.</p>
                  )}
                </section>
                <section className="card p-5">
                  <h2 className="text-lg font-semibold">Action checklist</h2>
                  <div className="mt-4 space-y-3">
                    {actions.map((action) => (
                      <label key={action.id} className="flex items-start gap-3 rounded-xl bg-white/4 p-3">
                        <input
                          type="checkbox"
                          checked={action.status === "completed"}
                          onChange={async () => {
                            await api(`/api/actions/${action.id}`, {
                              method: "PATCH",
                              body: JSON.stringify({ status: action.status === "completed" ? "pending" : "completed" }),
                            });
                            void load();
                          }}
                        />
                        <div>
                          <div className="font-medium">{action.title}</div>
                          <div className="text-sm text-[var(--muted)]">{action.description}</div>
                          <div className="text-xs text-[var(--muted)]">
                            {action.priority} · page {action.source_page || "n/a"}
                          </div>
                        </div>
                      </label>
                    ))}
                  </div>
                </section>
                <section className="card p-5">
                  <h2 className="text-lg font-semibold">Document assistant</h2>
                  <div className="mt-4 space-y-3">
                    {messages.map((message) => (
                      <div key={message.id} className={`rounded-xl p-3 ${message.role === "assistant" ? "bg-violet-500/10" : "bg-white/4"}`}>
                        <div className="text-xs uppercase tracking-wide text-[var(--muted)]">
                          {message.role} · {message.analysis_mode}
                        </div>
                        <p className="mt-1 text-sm">{message.content}</p>
                        {message.citations?.map((citation, index) => (
                          <p key={index} className="mt-2 text-xs text-[var(--muted)]">
                            Page {citation.page_number}: {citation.excerpt}
                          </p>
                        ))}
                      </div>
                    ))}
                  </div>
                  <form onSubmit={(event) => void ask(event)} className="mt-4 flex gap-2">
                    <input
                      className="input"
                      value={question}
                      onChange={(event) => setQuestion(event.target.value)}
                      placeholder="Ask about eligibility, deadlines, or required documents"
                    />
                    <button className="btn btn-primary">Ask</button>
                  </form>
                </section>
                {document.pages && document.pages.length > 0 && (
                  <section className="card p-5">
                    <h2 className="text-lg font-semibold">Extracted preview</h2>
                    {document.pages.map((page) => (
                      <pre key={page.page_number} className="mt-3 whitespace-pre-wrap text-sm text-[var(--muted)]">
                        Page {page.page_number}
                        {"\n"}
                        {page.extracted_text}
                      </pre>
                    ))}
                  </section>
                )}
              </>
            )}
          </>
        )}
      </div>
    </AppShell>
  );
}
