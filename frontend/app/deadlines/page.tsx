"use client";

import { useEffect, useMemo, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { api } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";
import type { DeadlineItem } from "@/types";

export default function DeadlinesPage() {
  const { user } = useAuth();
  const [items, setItems] = useState<DeadlineItem[]>([]);
  const [view, setView] = useState<"list" | "timeline" | "calendar">("list");

  const load = () => api<DeadlineItem[]>("/api/deadlines").then(setItems);

  useEffect(() => {
    void load();
  }, []);

  const grouped = useMemo(() => {
    const map = new Map<string, DeadlineItem[]>();
    items.forEach((item) => {
      const key = item.deadline_date ? new Date(item.deadline_date).toLocaleDateString() : "Unconfirmed";
      map.set(key, [...(map.get(key) || []), item]);
    });
    return Array.from(map.entries());
  }, [items]);

  return (
    <AppShell>
      <div className="space-y-6">
        <PageHeader
          title="Deadlines"
          lead={`Dates are shown in your timezone (${user?.timezone || "Asia/Yangon"}). Ambiguous dates stay unconfirmed.`}
        />
        <div className="flex flex-wrap gap-2">
          {(["list", "timeline", "calendar"] as const).map((item) => (
            <button key={item} className={`btn ${view === item ? "btn-primary" : "btn-secondary"}`} onClick={() => setView(item)}>
              {item}
            </button>
          ))}
        </div>
        {items.length === 0 ? (
          <EmptyState title="No deadlines" body="Analyze a document that contains dates, or wait for extraction to finish." />
        ) : view === "calendar" ? (
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {grouped.map(([day, dayItems]) => (
              <div key={day} className="card p-4">
                <div className="font-semibold">{day}</div>
                {dayItems.map((item) => (
                  <div key={item.id} className="mt-2 text-sm text-[var(--muted)]">{item.title}</div>
                ))}
              </div>
            ))}
          </div>
        ) : (
          <div className="space-y-3">
            {items.map((item) => (
              <div key={item.id} className={`card p-4 ${item.is_urgent ? "border-[rgba(154,77,15,0.4)]" : ""}`}>
                <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
                  <div>
                    <div className="font-medium">{item.title}</div>
                    <div className="mt-1 text-sm text-[var(--muted)]">
                      {item.document_title || "Manual"} · page {item.source_page || "n/a"} · {item.status}
                      {item.is_ambiguous ? " · Ambiguous date, not confirmed" : ""}
                      {item.countdown_days !== null && item.countdown_days !== undefined
                        ? ` · ${item.countdown_days} days`
                        : ""}
                    </div>
                  </div>
                  <input
                    type="date"
                    className="input w-full shrink-0 md:w-44"
                    value={item.deadline_date ? item.deadline_date.slice(0, 10) : ""}
                    onChange={async (event) => {
                      await api(`/api/deadlines/${item.id}`, {
                        method: "PATCH",
                        body: JSON.stringify({
                          deadline_date: event.target.value ? `${event.target.value}T00:00:00Z` : null,
                          is_ambiguous: false,
                          status: "upcoming",
                        }),
                      });
                      void load();
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
