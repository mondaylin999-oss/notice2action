"use client";

import { FormEvent, useEffect, useState } from "react";
import { AppShell } from "@/components/AppShell";
import { api } from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";
import type { Profile, User } from "@/types";

export default function SettingsPage() {
  const { user, refresh } = useAuth();
  const [profile, setProfile] = useState<Profile>({});
  const [fullName, setFullName] = useState("");
  const [timezone, setTimezone] = useState("Asia/Yangon");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    if (user) {
      setFullName(user.full_name);
      setTimezone(user.timezone);
    }
    api<Profile>("/api/profile").then(setProfile).catch(() => setProfile({}));
  }, [user]);

  const save = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    try {
      await api<User>("/api/profile", {
        method: "PUT",
        body: JSON.stringify({
          full_name: fullName,
          timezone,
          ...profile,
        }),
      });
      await refresh();
      setMessage("Settings saved.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to save settings");
    }
  };

  return (
    <AppShell>
      <form onSubmit={(event) => void save(event)} className="card max-w-2xl space-y-4 p-6 md:p-8">
        <h1 className="page-title">Settings</h1>
        <p className="text-sm text-[var(--muted)]">
          Profile details are used for eligibility analysis. Missing fields stay marked as insufficient information.
        </p>
        <label className="block text-sm font-medium">Full name</label>
        <input className="input" value={fullName} onChange={(e) => setFullName(e.target.value)} />
        <label className="block text-sm font-medium">Timezone</label>
        <input className="input" value={timezone} onChange={(e) => setTimezone(e.target.value)} />
        <label className="block text-sm font-medium">Education level</label>
        <input className="input" value={profile.education_level || ""} onChange={(e) => setProfile({ ...profile, education_level: e.target.value })} />
        <label className="block text-sm font-medium">Academic year</label>
        <input className="input" value={profile.academic_year || ""} onChange={(e) => setProfile({ ...profile, academic_year: e.target.value })} />
        <label className="block text-sm font-medium">Field of study</label>
        <input className="input" value={profile.field_of_study || ""} onChange={(e) => setProfile({ ...profile, field_of_study: e.target.value })} />
        <label className="block text-sm font-medium">Country</label>
        <input className="input" value={profile.country || ""} onChange={(e) => setProfile({ ...profile, country: e.target.value })} />
        <label className="block text-sm font-medium">GPA</label>
        <input
          className="input"
          type="number"
          step="0.01"
          value={profile.gpa ?? ""}
          onChange={(e) => setProfile({ ...profile, gpa: e.target.value ? Number(e.target.value) : null })}
        />
        {message && <p className="text-sm text-success">{message}</p>}
        {error && <p className="text-sm text-danger">{error}</p>}
        <button className="btn btn-primary">Save settings</button>
      </form>
    </AppShell>
  );
}
