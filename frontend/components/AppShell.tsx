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

  const nav = (onNavigate?: () => void) => (
    <nav className="mt-8 space-y-1">
      {links.map((link) => {
        const Icon = link.icon;
        const active = pathname.startsWith(link.href);
        return (
          <Link
            key={link.href}
            href={link.href}
            onClick={onNavigate}
            className={`nav-link ${active ? "nav-link-active" : ""}`}
          >
            <Icon size={18} />
            {t(language, link.key)}
          </Link>
        );
      })}
    </nav>
  );

  return (
    <div className="workspace-shell lg:pl-72">
        <aside className="workspace-sidebar fixed inset-y-0 left-0 z-30 hidden w-72 overflow-y-auto p-6 pb-32 lg:block">
          <Logo inverted />
          {nav()}
          <Link href="/documents/upload" className="btn btn-primary mt-8 w-full">
            <Upload size={16} />
            {t(language, "upload")}
          </Link>
        </aside>

        <div className="flex min-h-screen min-w-0 flex-1 flex-col">
          <header className="sticky top-0 z-20 border-b border-[var(--border)] bg-[rgba(243,238,228,0.88)] px-4 py-4 backdrop-blur md:px-8">
            <div className="flex items-center justify-between gap-3">
              <div className="flex min-w-0 items-center gap-3">
                <button className="icon-btn lg:hidden" onClick={() => setOpen(true)} aria-label="Open navigation">
                  <Menu size={18} />
                </button>
                <div className="hidden min-w-0 sm:block">
                  <div className="text-xs uppercase tracking-[0.16em] text-[var(--muted)]">Welcome back</div>
                  <div className="truncate font-semibold">{user.full_name}</div>
                </div>
              </div>
              <div className="flex shrink-0 items-center gap-2 md:gap-3">
                <select
                  className="input w-auto min-w-[7.4rem] py-2"
                  value={language}
                  onChange={(event) => void setLanguage(event.target.value as "en" | "my")}
                >
                  <option value="en">English</option>
                  <option value="my">မြန်မာ</option>
                </select>
                <div className="relative">
                  <button className="icon-btn" onClick={() => setShowNotes((value) => !value)} aria-label="Notifications">
                    <Bell size={18} />
                    {unread > 0 && <span className="absolute -right-1 -top-1 h-2.5 w-2.5 rounded-full bg-[var(--accent)]" />}
                  </button>
                  {showNotes && (
                    <div className="card absolute right-0 z-20 mt-2 w-[min(20rem,calc(100vw-2rem))] p-3">
                      {notifications.length === 0 && <p className="text-sm text-[var(--muted)]">No notifications yet.</p>}
                      {notifications.map((item) => (
                        <button
                          key={item.id}
                          className="inner-panel mb-2 w-full p-3 text-left"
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
                <button className="btn btn-secondary px-3 py-2 text-sm" onClick={logout}>
                  Sign out
                </button>
              </div>
            </div>
          </header>
          <main className="flex-1 px-4 py-6 pb-28 md:px-8 md:py-8 md:pb-32">{children}</main>
        </div>

      {open && (
        <div className="fixed inset-0 z-30 bg-[rgba(27,36,33,0.46)] lg:hidden">
          <div className="workspace-sidebar h-full w-[min(18rem,86vw)] p-6">
            <div className="mb-6 flex items-center justify-between">
              <Logo compact inverted />
              <button className="text-[#f4efe6]" onClick={() => setOpen(false)} aria-label="Close navigation">
                <X size={18} />
              </button>
            </div>
            {nav(() => setOpen(false))}
            <Link href="/documents/upload" className="btn btn-primary mt-8 w-full" onClick={() => setOpen(false)}>
              <Upload size={16} />
              {t(language, "upload")}
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
