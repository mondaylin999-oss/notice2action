import Link from "next/link";
import { Logo } from "@/components/Logo";

export default function HomePage() {
  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top,_rgba(90,167,255,0.16),_transparent_28%),var(--bg)]">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
        <Logo />
        <div className="flex gap-3">
          <Link href="/login" className="btn btn-secondary">
            Sign in
          </Link>
          <Link href="/register" className="btn btn-primary">
            Get started
          </Link>
        </div>
      </header>
      <main className="mx-auto grid max-w-6xl gap-10 px-6 py-16 lg:grid-cols-2 lg:items-center">
        <div>
          <p className="text-sm uppercase tracking-[0.2em] text-violet-300">AI document intelligence</p>
          <h1 className="mt-4 text-4xl font-semibold leading-tight lg:text-6xl">
            Turn complicated documents into clear actions.
          </h1>
          <p className="mt-5 max-w-xl text-lg text-[var(--muted)]">
            NOTICE2ACTION reads announcements, scholarships, internships, and official notices, then extracts
            deadlines, eligibility, required documents, and a practical checklist with source pages.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link href="/register" className="btn btn-primary">
              Analyze a document
            </Link>
            <Link href="/login" className="btn btn-secondary">
              Open workspace
            </Link>
          </div>
        </div>
        <div className="card p-6">
          <div className="text-sm text-[var(--muted)]">What you get</div>
          <ul className="mt-4 space-y-3 text-sm">
            <li>Structured extraction with evidence and page references</li>
            <li>Action checklists you can complete, edit, and filter</li>
            <li>Deadline calendar, timeline, and list views</li>
            <li>Grounded document Q&A in English or Burmese</li>
            <li>Clearly labeled demo mode when no AI key is configured</li>
          </ul>
        </div>
      </main>
    </div>
  );
}
