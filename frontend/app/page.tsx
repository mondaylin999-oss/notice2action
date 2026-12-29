import Link from "next/link";
import { Logo } from "@/components/Logo";

const features = [
  "Structured extraction with evidence and page references",
  "Action checklists you can complete, edit, and filter",
  "Deadline calendar, timeline, and list views",
  "Grounded document Q&A in English or Burmese",
  "Clearly labeled demo mode when no AI key is configured",
];

export default function HomePage() {
  return (
    <div className="min-h-screen">
      <header className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-5 py-6 md:px-6">
        <Logo />
        <div className="flex shrink-0 gap-2 md:gap-3">
          <Link href="/login" className="btn btn-secondary px-3 py-2 text-sm md:px-4 md:text-base">
            Sign in
          </Link>
          <Link href="/register" className="btn btn-primary px-3 py-2 text-sm md:px-4 md:text-base">
            Get started
          </Link>
        </div>
      </header>
      <main className="mx-auto grid max-w-6xl gap-10 px-5 py-10 md:px-6 lg:grid-cols-[1.15fr_0.85fr] lg:items-center lg:py-16">
        <div>
          <p className="chip">AI document intelligence</p>
          <h1 className="mt-5 max-w-3xl text-4xl font-semibold leading-[1.05] md:text-6xl">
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
        <div className="card p-6 md:p-8">
          <div className="text-sm uppercase tracking-[0.16em] text-[var(--muted)]">What you get</div>
          <ul className="mt-5 space-y-4">
            {features.map((feature) => (
              <li key={feature} className="inner-panel flex gap-3 p-3 text-sm">
                <span className="mt-1 h-2.5 w-2.5 shrink-0 rounded-full bg-[var(--accent)]" />
                <span>{feature}</span>
              </li>
            ))}
          </ul>
        </div>
      </main>
    </div>
  );
}
