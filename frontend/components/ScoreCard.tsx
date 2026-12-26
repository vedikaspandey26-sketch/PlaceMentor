"use client";

import { useEffect, useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { Award, CheckCircle2 } from "lucide-react";
import { easeOutProfessional } from "@/lib/motion";

export type InterviewScores = {
  correctness: number;
  communication: number;
  complexity: number;
  edge_cases: number;
};

const METRICS: { key: keyof InterviewScores; label: string; hint: string }[] = [
  { key: "correctness", label: "Correctness", hint: "Accuracy & problem solving" },
  { key: "communication", label: "Communication", hint: "Clarity & structured thinking" },
  { key: "complexity", label: "Complexity", hint: "Time & space trade-offs" },
  { key: "edge_cases", label: "Edge cases", hint: "Boundary & failure handling" },
];

function AnimatedScore({ target }: { target: number }) {
  const reduceMotion = useReducedMotion();
  const [value, setValue] = useState(reduceMotion ? target : 0);

  useEffect(() => {
    if (reduceMotion) {
      setValue(target);
      return;
    }
    let frame = 0;
    const totalFrames = 24;
    const timer = setInterval(() => {
      frame += 1;
      const next = Math.round((frame / totalFrames) * target);
      setValue(next);
      if (frame >= totalFrames) {
        clearInterval(timer);
        setValue(target);
      }
    }, 24);
    return () => clearInterval(timer);
  }, [target, reduceMotion]);

  return <span>{value}</span>;
}

export default function ScoreCard({
  scores,
  feedback,
  interviewType,
}: {
  scores: InterviewScores;
  feedback: string;
  interviewType: string;
}) {
  const reduceMotion = useReducedMotion();
  const avg = Math.round(
    ((scores.correctness + scores.communication + scores.complexity + scores.edge_cases) / 4) * 10
  ) / 10;

  return (
    <motion.section
      initial={reduceMotion ? false : { opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: easeOutProfessional }}
      className="surface-card p-6 sm:p-7"
      aria-label="Interview scorecard"
    >
      <div className="flex flex-wrap items-start justify-between gap-4 border-b border-border-subtle pb-5">
        <div>
          <span className="badge border-border-subtle bg-bg-secondary text-accent-light">
            <CheckCircle2 size={12} className="mr-1.5 text-accent-success" />
            {interviewType.replace("_", " ").toUpperCase()} · Completed
          </span>
          <h2 className="mt-3 text-xl font-semibold text-text-primary">Interview scorecard</h2>
          <p className="mt-1 text-sm text-text-secondary">
            Evaluated across four placement rubric dimensions (0–10).
          </p>
        </div>

        <div className="rounded-[14px] border border-border-strong bg-bg-secondary/60 px-5 py-3 text-center">
          <p className="flex items-center justify-center gap-1.5 text-xs font-medium uppercase tracking-wider text-text-muted">
            <Award size={13} className="text-accent-secondary" /> Overall
          </p>
          <p className="mt-1 font-mono text-2xl font-semibold text-text-primary">
            {avg.toFixed(1)}
            <span className="text-sm text-text-muted"> / 10</span>
          </p>
        </div>
      </div>

      <div className="mt-6 grid gap-4 sm:grid-cols-2">
        {METRICS.map((metric) => {
          const val = scores[metric.key];
          const color =
            val >= 8
              ? "var(--accent-success)"
              : val >= 5
              ? "var(--accent-primary)"
              : "var(--accent-warning)";
          return (
            <div
              key={metric.key}
              className="rounded-[12px] border border-border-subtle bg-bg-secondary/40 p-4"
            >
              <div className="flex items-center justify-between gap-3">
                <div>
                  <p className="text-sm font-medium text-text-primary">{metric.label}</p>
                  <p className="text-xs text-text-muted">{metric.hint}</p>
                </div>
                <p className="font-mono text-lg font-semibold text-text-primary">
                  <AnimatedScore target={val} />
                  <span className="text-xs text-text-muted">/10</span>
                </p>
              </div>
              <div
                className="mt-3 h-2 w-full overflow-hidden rounded-pill"
                style={{ backgroundColor: "var(--bg-surface)" }}
              >
                <motion.div
                  initial={reduceMotion ? false : { width: 0 }}
                  animate={{ width: `${Math.max(0, Math.min(100, val * 10))}%` }}
                  transition={{ duration: 0.65, ease: easeOutProfessional }}
                  className="h-full rounded-pill"
                  style={{ backgroundColor: color }}
                />
              </div>
            </div>
          );
        })}
      </div>

      {feedback ? (
        <div className="mt-6 rounded-[12px] border border-border-subtle bg-bg-secondary/35 p-4">
          <p className="text-xs font-medium uppercase tracking-wider text-text-muted">Evaluator feedback</p>
          <p className="mt-2 text-sm leading-6 text-text-secondary">{feedback}</p>
        </div>
      ) : null}
    </motion.section>
  );
}
