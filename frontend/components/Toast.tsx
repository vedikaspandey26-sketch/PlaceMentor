"use client";
import { CheckCircle2, AlertCircle, X } from "lucide-react";

export type ToastTone = "success" | "error" | "info";

export function Toast({
  tone = "info",
  message,
  onClose,
}: {
  tone?: ToastTone;
  message: string;
  onClose?: () => void;
}) {
  const toneStyles = {
    success: "border-[rgba(100,181,138,0.35)] text-text-primary",
    error: "border-[rgba(216,121,121,0.35)] text-text-primary",
    info: "border-border-strong text-text-primary",
  } as const;
  const Icon = tone === "success" ? CheckCircle2 : tone === "error" ? AlertCircle : AlertCircle;
  const iconColor =
    tone === "success" ? "text-accent-success" : tone === "error" ? "text-accent-danger" : "text-accent-secondary";

  return (
    <div className={`surface-card flex items-start gap-3 border p-4 shadow-card ${toneStyles[tone]}`} role="status" aria-live="polite">
      <Icon size={18} className={`mt-0.5 shrink-0 ${iconColor}`} />
      <p className="text-sm text-text-secondary">{message}</p>
      {onClose ? (
        <button
          onClick={onClose}
          className="ml-auto text-text-muted hover:text-text-primary"
          aria-label="Dismiss notification"
        >
          <X size={16} />
        </button>
      ) : null}
    </div>
  );
}

export default Toast;
