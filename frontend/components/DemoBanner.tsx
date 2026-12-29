"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { t } from "@/lib/i18n";
import { useAuth } from "@/hooks/useAuth";

export function DemoBanner() {
  const { language } = useAuth();
  const [demo, setDemo] = useState(true);

  useEffect(() => {
    api<{ demo_mode: boolean }>("/api/health")
      .then((data) => setDemo(data.demo_mode))
      .catch(() => setDemo(true));
  }, []);

  return (
    <div className="rounded-2xl border border-violet-400/20 bg-violet-500/10 px-4 py-3 text-sm text-violet-100">
      {demo ? t(language, "demoBanner") : t(language, "liveBanner")}
    </div>
  );
}
