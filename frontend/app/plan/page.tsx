import { CalendarDays } from "lucide-react";

export default function PlanPage() {
  return (
    <main className="section-container py-10">
      <div className="mb-8">
        <p className="text-sm font-medium text-accent-secondary">My Plan</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-text-primary">Your 7-day plan</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-text-secondary">
          A personalized, manageable plan will appear here after profile analysis and company selection.
        </p>
      </div>

      <div className="surface-card p-8">
        <div className="flex flex-col items-center justify-center py-10 text-center">
          <div className="flex h-12 w-12 items-center justify-center rounded-[12px] border border-border-subtle bg-bg-secondary text-accent-secondary">
            <CalendarDays size={22} />
          </div>
          <h2 className="mt-4 text-lg font-semibold text-text-primary">No plan generated yet</h2>
          <p className="mt-2 max-w-md text-sm leading-6 text-text-secondary">
            Complete onboarding and gap analysis to generate a 7-day plan tailored to your target companies.
          </p>
          <a href="/onboarding" className="btn-primary mt-6">Complete onboarding</a>
        </div>
      </div>
    </main>
  );
}
