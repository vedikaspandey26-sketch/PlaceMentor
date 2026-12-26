import { Mic } from "lucide-react";

export default function InterviewPage() {
  return (
    <main className="section-container py-10">
      <div className="mb-8">
        <p className="text-sm font-medium text-accent-secondary">Mock Interview</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-text-primary">Practice with AI feedback</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-text-secondary">
          Run realistic DSA, system design, and behavioral mock interviews with structured scoring.
        </p>
      </div>

      <div className="surface-card p-8">
        <div className="flex flex-col items-center justify-center py-10 text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-[12px] border border-border-subtle bg-bg-secondary text-accent-secondary">
            <Mic size={22} />
          </div>
          <h2 className="mt-4 text-lg font-semibold text-text-primary">Mock interviews coming in Phase 5</h2>
          <p className="mt-2 max-w-md text-sm leading-6 text-text-secondary">
            You’ll be able to start an interview, answer follow-ups, and receive a scorecard with actionable feedback.
          </p>
          <div className="mt-6 flex flex-wrap justify-center gap-3">
            <span className="badge border-border-subtle bg-bg-secondary text-text-secondary">DSA</span>
            <span className="badge border-border-subtle bg-bg-secondary text-text-secondary">System Design</span>
            <span className="badge border-border-subtle bg-bg-secondary text-text-secondary">Behavioral</span>
          </div>
        </div>
      </div>
    </main>
  );
}
