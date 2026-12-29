"use client";

export default function ErrorBoundary({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <div className="card max-w-lg p-8">
        <h1 className="text-2xl font-semibold">Something went wrong</h1>
        <p className="mt-3 text-sm text-[var(--muted)]">{error.message}</p>
        <button className="btn btn-primary mt-6" onClick={reset}>
          Try again
        </button>
      </div>
    </div>
  );
}
