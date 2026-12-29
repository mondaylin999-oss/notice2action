"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { Logo } from "@/components/Logo";
import { useAuth } from "@/hooks/useAuth";
import type { Language } from "@/types";

export default function RegisterPage() {
  const { register } = useAuth();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [language, setLanguage] = useState<Language>("en");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    if (!fullName.trim() || !email.includes("@") || password.length < 8) {
      setError("Enter your name, a valid email, and a password of at least 8 characters.");
      return;
    }
    setLoading(true);
    try {
      await register({ email, password, full_name: fullName, preferred_language: language });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to create account");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-shell">
      <aside className="auth-panel">
        <Logo inverted />
        <div>
          <p className="text-sm uppercase tracking-[0.18em] text-[#d7cfc3]">New workspace</p>
          <h2 className="mt-4 max-w-md text-4xl font-semibold leading-tight">Create an account and turn a notice into a checklist.</h2>
        </div>
        <p className="max-w-sm text-sm text-[#d7cfc3]">Choose English or Burmese. Demo analysis stays clearly labeled.</p>
      </aside>
      <div className="flex min-h-screen items-center justify-center px-4 py-10">
        <form onSubmit={onSubmit} className="card w-full max-w-md p-7 md:p-8">
          <Logo />
          <h1 className="mt-6 text-3xl font-semibold">Create account</h1>
          <label className="mt-6 block text-sm font-medium">Full name</label>
          <input className="input mt-2" value={fullName} onChange={(e) => setFullName(e.target.value)} />
          <label className="mt-4 block text-sm font-medium">Email</label>
          <input className="input mt-2" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <label className="mt-4 block text-sm font-medium">Password</label>
          <input className="input mt-2" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
          <label className="mt-4 block text-sm font-medium">Preferred language</label>
          <select className="input mt-2" value={language} onChange={(e) => setLanguage(e.target.value as Language)}>
            <option value="en">English</option>
            <option value="my">Burmese</option>
          </select>
          {error && <p className="mt-3 text-sm text-danger">{error}</p>}
          <button className="btn btn-primary mt-6 w-full" disabled={loading}>
            {loading ? "Creating..." : "Create account"}
          </button>
          <p className="mt-4 text-sm text-[var(--muted)]">
            Already registered? <Link href="/login" className="link-accent">Sign in</Link>
          </p>
        </form>
      </div>
    </div>
  );
}
