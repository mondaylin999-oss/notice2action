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
    <div className="flex min-h-screen items-center justify-center px-4">
      <form onSubmit={onSubmit} className="card w-full max-w-md p-8">
        <Logo />
        <h1 className="mt-6 text-2xl font-semibold">Create account</h1>
        <label className="mt-6 block text-sm">Full name</label>
        <input className="input mt-2" value={fullName} onChange={(e) => setFullName(e.target.value)} />
        <label className="mt-4 block text-sm">Email</label>
        <input className="input mt-2" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <label className="mt-4 block text-sm">Password</label>
        <input className="input mt-2" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
        <label className="mt-4 block text-sm">Preferred language</label>
        <select className="input mt-2" value={language} onChange={(e) => setLanguage(e.target.value as Language)}>
          <option value="en">English</option>
          <option value="my">Burmese</option>
        </select>
        {error && <p className="mt-3 text-sm text-rose-300">{error}</p>}
        <button className="btn btn-primary mt-6 w-full" disabled={loading}>
          {loading ? "Creating..." : "Create account"}
        </button>
        <p className="mt-4 text-sm text-[var(--muted)]">
          Already registered? <Link href="/login" className="text-violet-300">Sign in</Link>
        </p>
      </form>
    </div>
  );
}
