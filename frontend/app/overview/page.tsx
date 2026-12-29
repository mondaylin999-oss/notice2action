"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { DemoBanner } from "@/components/DemoBanner";
import { EmptyState } from "@/components/EmptyState";
import { api } from "@/lib/api";
import type { DashboardData } from "@/types";

export default function OverviewPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<DashboardData>("/api/dashboard")
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : "Unable to load dashboard"));
  }, []);

  return (
    <AppShell>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-semibold">Overview</h1>
          <p className="mt-2 text-[var(--muted)]">Live workspace metrics from your documents and actions.</p>
        </div>
        <DemoBanner />
        {error && <p className="text-rose-300">{error}</p>}
        {!data && !error && <p className="text-[var(--muted)]">Loading dashboard...</p>}
        {data && (
          <>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
              {[
                ["Total documents", data.totals.documents],
                ["Analyzed", data.totals.analyzed],
                ["Pending actions", data.totals.pending_actions],
                ["Completed actions", data.totals.completed_actions],
                ["Upcoming deadlines", data.totals.upcoming_deadlines],
              ].map(([label, value]) => (
                <div key={String(label)} className="card p-5">
                  <div className="text-sm text-[var(--muted)]">{label}</div>
                  <div className="mt-3 text-3xl font-semibold">{value}</div>
                </div>
              ))}
            </div>
            <div className="grid gap-6 xl:grid-cols-2">
              <section className="card p-5">
                <div className="mb-4 flex items-center justify-between">
                  <h2 className="text-lg font-semibold">Recent documents</h2>
                  <Link href="/documents" className="text-sm text-violet-300">View all</Link>
                </div>
                {data.recent_documents.length === 0 ? (
                  <EmptyState title="No documents yet" body="Upload a notice or import a sample document to begin." />
                ) : (
                  <div className="space-y-3">
                    {data.recent_documents.map((item) => (
                      <Link key={item.id} href={`/documents/${item.id}`} className="block rounded-xl bg-white/4 p-3">
                        <div className="font-medium">{item.title}</div>
                        <div className="mt-1 text-xs text-[var(--muted)]">
                          {item.category} · {item.processing_status} · {item.action_count} actions
                        </div>
                      </Link>
                    ))}
                  </div>
                )}
              </section>
              <section className="card p-5">
                <h2 className="text-lg font-semibold">Upcoming deadlines</h2>
                <div className="mt-4 space-y-3">
                  {data.upcoming_deadlines.length === 0 && (
                    <p className="text-sm text-[var(--muted)]">No confirmed upcoming deadlines.</p>
                  )}
                  {data.upcoming_deadlines.map((item) => (
                    <div key={item.id} className="rounded-xl bg-white/4 p-3">
                      <div className="font-medium">{item.title}</div>
                      <div className="mt-1 text-xs text-[var(--muted)]">
                        {item.document_title} · {new Date(item.deadline_date).toLocaleDateString()}
                        {item.is_urgent ? " · Urgent" : ""}
                      </div>
                    </div>
                  ))}
                </div>
              </section>
            </div>
            <div className="grid gap-6 xl:grid-cols-2">
              <section className="card p-5">
                <h2 className="text-lg font-semibold">Action progress</h2>
                <p className="mt-3 text-sm text-[var(--muted)]">
                  {data.action_progress.completed} completed · {data.action_progress.pending} pending
                </p>
                <div className="mt-4 h-3 overflow-hidden rounded-full bg-white/8">
                  <div
                    className="h-full bg-gradient-to-r from-violet-500 to-blue-400"
                    style={{
                      width: `${
                        data.action_progress.completed + data.action_progress.pending === 0
                          ? 0
                          : (data.action_progress.completed /
                              (data.action_progress.completed + data.action_progress.pending)) *
                            100
                      }%`,
                    }}
                  />
                </div>
              </section>
              <section className="card p-5">
                <h2 className="text-lg font-semibold">Activity timeline</h2>
                <div className="mt-4 space-y-3">
                  {data.activity.length === 0 && <p className="text-sm text-[var(--muted)]">No activity yet.</p>}
                  {data.activity.map((item) => (
                    <div key={item.id} className="border-l border-violet-400/40 pl-3">
                      <div className="text-sm">{item.message}</div>
                      <div className="text-xs text-[var(--muted)]">{new Date(item.created_at).toLocaleString()}</div>
                    </div>
                  ))}
                </div>
              </section>
            </div>
          </>
        )}
      </div>
    </AppShell>
  );
}
