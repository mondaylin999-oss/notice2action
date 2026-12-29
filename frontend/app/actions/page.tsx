"use client";

import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { EmptyState } from "@/components/EmptyState";
import { PageHeader } from "@/components/PageHeader";
import { api } from "@/lib/api";
import type { ActionItem } from "@/types";

export default function ActionsPage() {
  const [actions, setActions] = useState<ActionItem[]>([]);
  const [status, setStatus] = useState("");
  const [priority, setPriority] = useState("");
  const [title, setTitle] = useState("");
  const [editing, setEditing] = useState<ActionItem | null>(null);

  const load = () => {
    const params = new URLSearchParams();
    if (status) params.set("status", status);
    if (priority) params.set("priority", priority);
    api<ActionItem[]>(`/api/actions?${params.toString()}`).then(setActions);
  };

  useEffect(() => {
    load();
  }, [status, priority]);

  const addTask = async (event: FormEvent) => {
    event.preventDefault();
    if (!title.trim()) return;
    await api("/api/actions", { method: "POST", body: JSON.stringify({ title, priority: "medium" }) });
    setTitle("");
    load();
  };

  return (
    <AppShell>
      <div className="space-y-6">
        <PageHeader title="Action Center" lead="Complete, edit, filter, and add tasks generated from your documents." />
        <div className="flex flex-wrap gap-3">
          <select className="input w-auto" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All statuses</option>
            <option value="pending">Pending</option>
            <option value="in_progress">In progress</option>
            <option value="completed">Completed</option>
          </select>
          <select className="input w-auto" value={priority} onChange={(e) => setPriority(e.target.value)}>
            <option value="">All priorities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
        </div>
        <form onSubmit={(event) => void addTask(event)} className="card flex flex-col gap-2 p-4 sm:flex-row">
          <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Add a custom task" />
          <button className="btn btn-primary">Add</button>
        </form>
        {actions.length === 0 ? (
          <EmptyState title="No actions" body="Analyze a document or add a custom task." />
        ) : (
          <div className="space-y-3">
            {actions.map((action) => (
              <div key={action.id} className="card p-4">
                {editing?.id === action.id ? (
                  <div className="space-y-2">
                    <input
                      className="input"
                      value={editing.title}
                      onChange={(e) => setEditing({ ...editing, title: e.target.value })}
                    />
                    <textarea
                      className="input"
                      value={editing.description || ""}
                      onChange={(e) => setEditing({ ...editing, description: e.target.value })}
                    />
                    <button
                      className="btn btn-primary"
                      onClick={async () => {
                        await api(`/api/actions/${action.id}`, {
                          method: "PATCH",
                          body: JSON.stringify({ title: editing.title, description: editing.description }),
                        });
                        setEditing(null);
                        load();
                      }}
                    >
                      Save
                    </button>
                  </div>
                ) : (
                  <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
                    <div>
                      <div className="font-medium">{action.title}</div>
                      <div className="text-sm text-[var(--muted)]">{action.description}</div>
                      <div className="mt-2 flex flex-wrap gap-2">
                        <span className="chip">{action.priority}</span>
                        <span className="chip">{action.status}</span>
                        <span className="text-xs text-[var(--muted)]">page {action.source_page || "n/a"}</span>
                      </div>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <button
                        className="btn btn-secondary"
                        onClick={async () => {
                          await api(`/api/actions/${action.id}`, {
                            method: "PATCH",
                            body: JSON.stringify({ status: action.status === "completed" ? "pending" : "completed" }),
                          });
                          load();
                        }}
                      >
                        {action.status === "completed" ? "Mark pending" : "Mark completed"}
                      </button>
                      <button className="btn btn-secondary" onClick={() => setEditing(action)}>Edit</button>
                      <button
                        className="btn btn-secondary"
                        onClick={async () => {
                          await api(`/api/actions/${action.id}`, { method: "DELETE" });
                          load();
                        }}
                      >
                        Delete
                      </button>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
