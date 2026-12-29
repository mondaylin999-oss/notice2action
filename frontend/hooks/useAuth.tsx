"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { clearToken, fetchCurrentUser, getStoredToken, saveToken } from "@/lib/auth";
import type { Language, User } from "@/types";

type AuthContextValue = {
  user: User | null;
  loading: boolean;
  language: Language;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: { email: string; password: string; full_name: string; preferred_language: Language }) => Promise<void>;
  logout: () => void;
  refresh: () => Promise<void>;
  setLanguage: (language: Language) => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  const refresh = async () => {
    const token = getStoredToken();
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const current = await fetchCurrentUser();
      setUser(current);
    } catch {
      clearToken();
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void refresh();
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      loading,
      language: user?.preferred_language || "en",
      login: async (email, password) => {
        const result = await api<{ access_token: string }>("/api/auth/login", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });
        saveToken(result.access_token);
        await refresh();
        router.push("/overview");
      },
      register: async (payload) => {
        const result = await api<{ access_token: string }>("/api/auth/register", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        saveToken(result.access_token);
        await refresh();
        router.push("/overview");
      },
      logout: () => {
        clearToken();
        setUser(null);
        router.push("/login");
      },
      refresh,
      setLanguage: async (language) => {
        const updated = await api<User>("/api/profile", {
          method: "PUT",
          body: JSON.stringify({ preferred_language: language }),
        });
        setUser(updated);
      },
    }),
    [user, loading, router],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
}
