"use client";
import { type LucideIcon } from "lucide-react";

type StatCardProps = {
  label: string;
  value: string | number;
  icon?: LucideIcon;
  hint?: string;
};

export default function StatCard({ label, value, icon: Icon, hint }: StatCardProps) {
  return (
    <div className="surface-card p-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm text-text-muted">{label}</p>
          <p className="mt-2 text-2xl font-semibold tracking-tight text-text-primary">{value}</p>
          {hint ? <p className="mt-1.5 text-xs text-text-secondary">{hint}</p> : null}
        </div>
        {Icon ? (
          <div className="inline-flex h-9 w-9 items-center justify-center rounded-[10px] border border-border-subtle bg-bg-secondary text-accent-secondary">
            <Icon size={18} />
          </div>
        ) : null}
      </div>
    </div>
  );
}
