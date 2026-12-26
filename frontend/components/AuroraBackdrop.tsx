/**
 * Subtle background layer retained for structural compatibility.
 * Intentionally minimal to preserve the professional navy aesthetic (no colorful aurora).
 */
export function AuroraBackdrop() {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 z-0 overflow-hidden">
      <div
        className="absolute -top-24 left-1/2 h-[420px] w-[720px] -translate-x-1/2 rounded-full"
        style={{
          background:
            "radial-gradient(ellipse at center, rgba(71,125,187,0.16) 0%, rgba(71,125,187,0.06) 35%, rgba(71,125,187,0) 72%)",
          filter: "blur(2px)",
        }}
      />
    </div>
  );
}

export default AuroraBackdrop;
