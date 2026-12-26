"use client";

import { Check, Clock, ExternalLink, Loader2 } from "lucide-react";

export type TaskResourceLink = {
  label: string;
  url: string;
};

export type PlanTask = {
  id: number;
  day: number;
  title: string;
  description: string;
  task_type: string;
  est_minutes: number;
  resource_query: string;
  resources?: {
    query?: string;
    links?: TaskResourceLink[];
  } | null;
  is_done: boolean;
};

const TYPE_STYLES: Record<string, { label: string; border: string; color: string }> = {
  DSA: {
    label: "DSA",
    border: "rgba(111, 159, 209, 0.35)",
    color: "var(--accent-light)",
  },
  SystemDesign: {
    label: "System Design",
    border: "rgba(213, 173, 98, 0.35)",
    color: "var(--accent-warning)",
  },
  Behavioral: {
    label: "Behavioral",
    border: "rgba(100, 181, 138, 0.35)",
    color: "var(--accent-success)",
  },
  Core: {
    label: "Core CS",
    border: "rgba(190, 211, 232, 0.28)",
    color: "var(--text-secondary)",
  },
};

export default function TaskCard({
  task,
  onToggle,
  busy = false,
}: {
  task: PlanTask;
  onToggle: (task: PlanTask) => void;
  busy?: boolean;
}) {
  const meta = TYPE_STYLES[task.task_type] || TYPE_STYLES.Core;
  const links = task.resources?.links || [];

  return (
    <article
      className={`rounded-[14px] border p-4 transition-colors duration-200 sm:p-5 ${
        task.is_done
          ? "border-[rgba(100,181,138,0.28)] bg-[rgba(16,36,59,0.55)]"
          : "border-border-subtle bg-bg-secondary/45 hover:border-border-strong"
      }`}
    >
      <div className="flex items-start gap-3.5">
        <button
          type="button"
          onClick={() => onToggle(task)}
          disabled={busy}
          aria-pressed={task.is_done}
          aria-label={task.is_done ? `Mark "${task.title}" incomplete` : `Mark "${task.title}" complete`}
          className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-[7px] border transition-all duration-200 disabled:opacity-60 ${
            task.is_done
              ? "border-[rgba(100,181,138,0.5)] bg-[rgba(100,181,138,0.16)] text-accent-success"
              : "border-border-strong bg-bg-elevated text-transparent hover:border-accent-secondary"
          }`}
        >
          {busy ? <Loader2 size={13} className="animate-spin text-accent-secondary" /> : <Check size={14} strokeWidth={2.5} />}
        </button>

        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3
              className={`text-sm font-semibold leading-5 transition-colors sm:text-[15px] ${
                task.is_done ? "text-text-muted line-through" : "text-text-primary"
              }`}
            >
              {task.title}
            </h3>
            <div className="flex flex-wrap items-center gap-2">
              <span
                className="badge !py-0.5 !text-[11px]"
                style={{
                  borderColor: meta.border,
                  color: meta.color,
                  backgroundColor: "var(--bg-elevated)",
                }}
              >
                {meta.label}
              </span>
              <span className="inline-flex items-center gap-1 font-mono text-xs text-text-muted">
                <Clock size={12} />
                {task.est_minutes}m
              </span>
            </div>
          </div>

          <p className={`mt-2 text-sm leading-6 ${task.is_done ? "text-text-muted" : "text-text-secondary"}`}>
            {task.description}
          </p>

          {(links.length > 0 || task.resource_query) && (
            <div className="mt-3 flex flex-wrap items-center gap-2">
              {links.length > 0 ? (
                links.map((link) => (
                  <a
                    key={link.url}
                    href={link.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1.5 rounded-pill border border-border-subtle bg-bg-elevated px-2.5 py-1 text-xs font-medium text-accent-light transition-colors hover:border-border-strong hover:text-text-primary"
                  >
                    {link.label}
                    <ExternalLink size={11} />
                  </a>
                ))
              ) : (
                <a
                  href={`https://www.youtube.com/results?search_query=${encodeURIComponent(task.resource_query)}`}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 rounded-pill border border-border-subtle bg-bg-elevated px-2.5 py-1 text-xs font-medium text-accent-light transition-colors hover:border-border-strong hover:text-text-primary"
                >
                  Search: {task.resource_query}
                  <ExternalLink size={11} />
                </a>
              )}
            </div>
          )}
        </div>
      </div>
    </article>
  );
}
