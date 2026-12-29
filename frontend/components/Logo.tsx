export function Logo({ compact = false }: { compact?: boolean }) {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500 to-blue-500 text-sm font-bold">
        N2
      </div>
      {!compact && (
        <div>
          <div className="text-sm font-semibold tracking-wide">NOTICE2ACTION</div>
          <div className="text-xs text-[var(--muted)]">Document intelligence</div>
        </div>
      )}
    </div>
  );
}
