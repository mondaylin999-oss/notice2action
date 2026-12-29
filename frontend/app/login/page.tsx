"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { Logo } from "@/components/Logo";
import { useAuth } from "@/hooks/useAuth";

export default function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    if (!email || password.length < 8) {
      setError("Enter a valid email and a password with at least 8 characters.");
      return;
    }
    setLoading(true);
    try {
      await login(email, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to sign in");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-shell">
      <aside className="auth-panel">
        <Logo inverted />
        <div>
          <p className="text-sm uppercase tracking-[0.18em] text-[#d7cfc3]">Workspace access</p>
          <h2 className="mt-4 max-w-md text-4xl font-semibold leading-tight">Return to your notices, actions, and deadlines.</h2>
        </div>
        <p className="max-w-sm text-sm text-[#d7cfc3]">Demo mode stays labeled, and your data remains in this browser for the GitHub Pages demo.</p>
      </aside>
      <div className="flex min-h-screen items-center justify-center px-4 py-10">
        <form onSubmit={onSubmit} className="card w-full max-w-md p-7 md:p-8">
          <Logo />
          <h1 className="mt-6 text-3xl font-semibold">Sign in</h1>
          <p className="mt-2 text-sm text-[var(--muted)]">Access your documents, actions, and deadlines.</p>
          <label className="mt-6 block text-sm font-medium">Email</label>
          <input className="input mt-2" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <label className="mt-4 block text-sm font-medium">Password</label>
          <input className="input mt-2" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
          {error && <p className="mt-3 text-sm text-danger">{error}</p>}
          <button className="btn btn-primary mt-6 w-full" disabled={loading}>
            {loading ? "Signing in..." : "Sign in"}
          </button>
          <p className="mt-4 text-sm text-[var(--muted)]">
            No account? <Link href="/register" className="link-accent">Create one</Link>
          </p>
        </form>
      </div>
    </div>
  );
}
