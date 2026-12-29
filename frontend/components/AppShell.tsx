"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import {
  Bell,
  CalendarDays,
  CheckSquare,
  FileText,
  LayoutDashboard,
  Menu,
  MessageSquare,
  Settings,
  Upload,
  X,
} from "lucide-react";
import { Logo } from "@/components/Logo";
import { api } from "@/lib/api";
import { t } from "@/lib/i18n";
import { useAuth } from "@/hooks/useAuth";
import type { NotificationItem } from "@/types";

const links = [
  { href: "/overview", key: "overview", icon: LayoutDashboard },
  { href: "/documents", key: "documents", icon: FileText },
  { href: "/actions", key: "actions", icon: CheckSquare },
  { href: "/deadlines", key: "deadlines", icon: CalendarDays },
  { href: "/assistant", key: "assistant", icon: MessageSquare },
  { href: "/settings", key: "settings", icon: Settings },
] as const;

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, loading, logout, language, setLanguage } = useAuth();
  const [open, setOpen] = useState(false);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [showNotes, setShowNotes] = useState(false);

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [loading, user, router]);

  useEffect(() => {
    if (!user) return;
    api<NotificationItem[]>("/api/notifications")
      .then(setNotifications)
      .catch(() => setNotifications([]));
  }, [user, pathname]);

  if (loading || !user) {
    return <div className="flex min-h-screen items-center justify-center text-[var(--muted)]">Loading workspace...</div>;
  }

  const unread = notifications.filter((item) => !item.is_read).length;

  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top,_rgba(124,108,255,0.12),_transparent_32%),var(--bg)]">
      <div className="mx-auto flex min-h-screen max-w-[1440px]">
        <aside className="hidden w-72 shrink-0 border-r border-white/5 p-6 lg:block">
          <Logo />
          <nav className="mt-8 space-y-1">
            {links.map((link) => {
              const Icon = link.icon;
              const active = pathname.startsWith(link.href);
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm ${
                    active ? "bg-white/8 text-white" : "text-[var(--muted)] hover:bg-white/5 hover:text-white"
                  }`}
                >
                  <Icon size={18} />
                  {t(language, link.key)}
                </Link>
              );
            })}
          </nav>
          <Link href="/documents/upload" className="btn btn-primary mt-8 w-full">
            <Upload size={16} />
            {t(language, "upload")}
          </Link>
        </aside>

        <div className="flex min-w-0 flex-1 flex-col">
          <header className="flex items-center justify-between border-b border-white/5 px-4 py-4 lg:px-8">
            <div className="flex items-center gap-3">
              <button className="rounded-xl border border-white/10 p-2 lg:hidden" onClick={() => setOpen(true)}>
                <Menu size={18} />
              </button>
              <div>
                <div className="text-sm text-[var(--muted)]">Welcome back</div>
                <div className="font-semibold">{user.full_name}</div>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <select
                className="input w-auto py-2"
                value={language}
                onChange={(event) => void setLanguage(event.target.value as "en" | "my")}
              >
                <option value="en">English</option>
                <option value="my">မြန်မာ</option>
              </select>
              <div className="relative">
                <button className="rounded-xl border border-white/10 p-2" onClick={() => setShowNotes((value) => !value)}>
                  <Bell size={18} />
                  {unread > 0 && <span className="absolute -right-1 -top-1 h-2.5 w-2.5 rounded-full bg-violet-400" />}
                </button>
                {showNotes && (
                  <div className="card absolute right-0 z-20 mt-2 w-80 p-3">
                    {notifications.length === 0 && <p className="text-sm text-[var(--muted)]">No notifications yet.</p>}
                    {notifications.map((item) => (
                      <button
                        key={item.id}
                        className="mb-2 w-full rounded-xl bg-white/4 p-3 text-left"
                        onClick={() => {
                          void api(`/api/notifications/${item.id}/read`, { method: "POST" });
                          setNotifications((current) =>
                            current.map((note) => (note.id === item.id ? { ...note, is_read: true } : note)),
                          );
                        }}
                      >
                        <div className="text-sm font-medium">{item.title}</div>
                        <div className="text-xs text-[var(--muted)]">{item.body}</div>
                      </button>
                    ))}
                  </div>
                )}
              </div>
              <button className="btn btn-secondary" onClick={logout}>
                Sign out
              </button>
            </div>
          </header>
          <main className="flex-1 px-4 py-6 lg:px-8">{children}</main>
        </div>
      </div>

      {open && (
        <div className="fixed inset-0 z-30 bg-black/50 lg:hidden">
          <div className="h-full w-72 bg-[var(--bg-elevated)] p-6">
            <div className="mb-6 flex items-center justify-between">
              <Logo compact />
              <button onClick={() => setOpen(false)}>
                <X size={18} />
              </button>
            </div>
            <nav className="space-y-1">
              {links.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  onClick={() => setOpen(false)}
                  className="block rounded-xl px-3 py-2 text-sm text-[var(--muted)] hover:bg-white/5 hover:text-white"
                >
                  {t(language, link.key)}
                </Link>
              ))}
            </nav>
          </div>
        </div>
      )}
    </div>
  );
}
