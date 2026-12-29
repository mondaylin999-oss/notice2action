export function Logo({ compact = false, inverted = false }: { compact?: boolean; inverted?: boolean }) {
  return (
    <div className="flex items-center gap-3">
      <div className="flex h-11 w-11 items-center justify-center rounded-[1.05rem] bg-[var(--accent)] text-sm font-bold tracking-wide text-[#fffaf4] shadow-[0_10px_18px_rgba(196,92,38,0.28)]">
        N2
      </div>
      {!compact && (
        <div>
          <div className={`text-sm font-semibold tracking-[0.16em] ${inverted ? "text-[#f6f0e6]" : "text-[var(--text)]"}`}>
            NOTICE2ACTION
          </div>
          <div className={`text-xs ${inverted ? "text-[#d7cfc3]" : "text-[var(--muted)]"}`}>Document intelligence</div>
        </div>
      )}
    </div>
  );
}
