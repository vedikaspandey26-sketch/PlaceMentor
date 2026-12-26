"use client";

import { motion, useReducedMotion } from "framer-motion";
import { AlertTriangle, CheckCircle2, ClipboardCheck, Sparkles, TrendingUp } from "lucide-react";
import { easeOutProfessional } from "@/lib/motion";
import type { PlanTask } from "@/components/TaskCard";

export default function ProgressTracker({
  tasks,
  completionPct,
  quizAvg,
  quizAttempts,
  status,
  selectedDay,
  onSelectDay,
}: {
  tasks: PlanTask[];
  completionPct: number;
  quizAvg: number | null;
  quizAttempts: number;
  status: string;
  selectedDay: number | null;
  onSelectDay: (day: number | null) => void;
}) {
  const reduceMotion = useReducedMotion();
  const completedCount = tasks.filter((t) => t.is_done).length;
  const totalCount = tasks.length;
  const lowCompletion = completionPct < 50;
  const lowQuiz = quizAvg !== null && quizAvg < 70;
  const needsReplan = lowCompletion || lowQuiz;

  const days = [1, 2, 3, 4, 5, 6, 7].map((day) => {
    const dayTasks = tasks.filter((t) => t.day === day);
    const done = dayTasks.filter((t) => t.is_done).length;
    return {
      day,
      done,
      total: dayTasks.length,
      complete: dayTasks.length > 0 && done === dayTasks.length,
    };
  });

  return (
    <section className="surface-card p-5 sm:p-6" aria-label="7-day progress tracker">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="text-lg font-semibold text-text-primary">Weekly progress</h2>
            <span
              className="badge"
              style={{
                borderColor:
                  status === "replanned"
                    ? "rgba(213, 173, 98, 0.38)"
                    : "rgba(111, 159, 209, 0.38)",
                color: status === "replanned" ? "var(--accent-warning)" : "var(--accent-light)",
                backgroundColor: "var(--bg-secondary)",
              }}
            >
              {status === "replanned" ? <Sparkles size={11} className="mr-1" /> : <TrendingUp size={11} className="mr-1" />}
              {status === "replanned" ? "Replanned" : "Active plan"}
            </span>
          </div>
          <p className="mt-1 text-sm text-text-secondary">
            LangGraph checks your completion rate (&lt; 50%) and quiz average (&lt; 70%) to adapt your week.
          </p>
        </div>

        <div className="grid grid-cols-2 gap-3 sm:flex sm:gap-4">
          <div className="rounded-[12px] border border-border-subtle bg-bg-secondary/50 px-4 py-2.5 text-right">
            <p className="text-[11px] font-medium uppercase tracking-wider text-text-muted">Completion</p>
            <p className="mt-0.5 font-mono text-xl font-semibold text-text-primary">
              {Math.round(completionPct)}%
            </p>
            <p className="text-[11px] text-text-muted">
              {completedCount} / {totalCount} tasks
            </p>
          </div>
          <div className="rounded-[12px] border border-border-subtle bg-bg-secondary/50 px-4 py-2.5 text-right">
            <p className="text-[11px] font-medium uppercase tracking-wider text-text-muted">Quiz avg</p>
            <p
              className="mt-0.5 font-mono text-xl font-semibold"
              style={{
                color:
                  quizAvg === null
                    ? "var(--text-muted)"
                    : lowQuiz
                    ? "var(--accent-warning)"
                    : "var(--accent-success)",
              }}
            >
              {quizAvg === null ? "—" : `${Math.round(quizAvg)}%`}
            </p>
            <p className="text-[11px] text-text-muted">
              {quizAttempts === 0 ? "No attempts yet" : `${quizAttempts} ${quizAttempts === 1 ? "attempt" : "attempts"}`}
            </p>
          </div>
        </div>
      </div>

      {/* Main completion bar */}
      <div className="mt-5">
        <div
          className="h-2.5 w-full overflow-hidden rounded-pill"
          style={{ backgroundColor: "var(--bg-secondary)" }}
        >
          <motion.div
            initial={reduceMotion ? false : { width: 0 }}
            animate={{ width: `${Math.max(0, Math.min(100, completionPct))}%` }}
            transition={{ duration: 0.45, ease: easeOutProfessional }}
            className="h-full rounded-pill"
            style={{
              backgroundColor: lowCompletion ? "var(--accent-warning)" : "var(--accent-primary)",
            }}
          />
        </div>
        <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-xs">
          {needsReplan ? (
            <span className="inline-flex items-center gap-1.5 text-accent-warning">
              <AlertTriangle size={13} />
              Below target threshold — click &ldquo;Verify &amp; adapt&rdquo; to trigger a lighter replan.
            </span>
          ) : (
            <span className="inline-flex items-center gap-1.5 text-accent-success">
              <ClipboardCheck size={13} />
              On track across completion and checkpoint quizzes.
            </span>
          )}
          <span className="text-text-muted">Target: ≥ 50% tasks · ≥ 70% quiz</span>
        </div>
      </div>

      {/* Day filter pills */}
      <div className="mt-5 flex flex-wrap items-center gap-2 border-t border-border-subtle pt-4">
        <button
          type="button"
          onClick={() => onSelectDay(null)}
          className={`rounded-pill border px-3 py-1.5 text-xs font-medium transition-colors ${
            selectedDay === null
              ? "border-accent-primary/60 bg-[rgba(71,125,187,0.18)] text-text-primary"
              : "border-border-subtle bg-bg-secondary/40 text-text-secondary hover:border-border-strong hover:text-text-primary"
          }`}
        >
          All days
        </button>
        {days.map((d) => {
          const active = selectedDay === d.day;
          return (
            <button
              key={d.day}
              type="button"
              onClick={() => onSelectDay(active ? null : d.day)}
              className={`inline-flex items-center gap-1.5 rounded-pill border px-3 py-1.5 text-xs font-medium transition-colors ${
                active
                  ? "border-accent-primary/60 bg-[rgba(71,125,187,0.18)] text-text-primary"
                  : d.complete
                  ? "border-[rgba(100,181,138,0.35)] bg-[rgba(100,181,138,0.1)] text-accent-success"
                  : "border-border-subtle bg-bg-secondary/40 text-text-secondary hover:border-border-strong hover:text-text-primary"
              }`}
            >
              {d.complete ? <CheckCircle2 size={12} /> : null}
              Day {d.day}
              <span className="font-mono text-[10px] opacity-80">
                {d.done}/{d.total}
              </span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
