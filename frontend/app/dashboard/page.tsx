import { Target, TrendingUp, CalendarCheck2, Clock } from "lucide-react";
import StatCard from "@/components/StatCard";

export default function DashboardPage() {
  return (
    <main className="section-container py-10">
      <div className="mb-8 flex flex-col gap-2">
        <p className="text-sm font-medium text-accent-secondary">Dashboard</p>
        <h1 className="text-3xl font-semibold tracking-tight text-text-primary">Your placement readiness</h1>
        <p className="max-w-2xl text-sm leading-6 text-text-secondary">
          This dashboard will show your skill radar, gap analysis, and weekly progress once your profile is connected.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Overall readiness" value="68%" hint="Baseline estimate" icon={Target} />
        <StatCard label="Skill gaps tracked" value="4" hint="2 moderate, 1 critical" icon={TrendingUp} />
        <StatCard label="Tasks this week" value="0 / 12" hint="Plan will appear in Phase 4" icon={CalendarCheck2} />
        <StatCard label="Study time" value="0 min" hint="This week" icon={Clock} />
      </div>

      <div className="mt-6 grid gap-4 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="surface-card p-6">
          <div className="flex items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-semibold text-text-primary">Skill radar</h2>
              <p className="mt-1 text-sm text-text-secondary">Visual readiness by skill area.</p>
            </div>
            <span className="badge border-border-subtle bg-bg-secondary text-text-muted">Phase 3</span>
          </div>
          <div className="mt-6 flex h-72 items-center justify-center rounded-[12px] border border-dashed border-border-subtle bg-bg-secondary/30">
            <p className="text-sm text-text-muted">Radar chart will render here after gap analysis is connected.</p>
          </div>
        </div>

        <div className="surface-card p-6">
          <h2 className="text-lg font-semibold text-text-primary">Top priorities</h2>
          <p className="mt-1 text-sm text-text-secondary">Focus areas with the highest impact.</p>
          <div className="mt-5 space-y-3">
            {[
              { name: "System Design", level: "Critical", note: "Build fundamentals and practice trade-offs." },
              { name: "Data Structures & Algorithms", level: "Moderate", note: "Increase medium-problem consistency." },
              { name: "CS Fundamentals", level: "Moderate", note: "Revise OS, DBMS, and networking." },
            ].map((item) => (
              <div key={item.name} className="rounded-[12px] border border-border-subtle bg-bg-secondary/40 p-4">
                <div className="flex items-center justify-between gap-3">
                  <p className="text-sm font-medium text-text-primary">{item.name}</p>
                  <span
                    className={`badge ${
                      item.level === "Critical"
                        ? "border-[rgba(216,121,121,0.35)] text-accent-danger"
                        : "border-[rgba(213,173,98,0.35)] text-accent-warning"
                    }`}
                  >
                    {item.level}
                  </span>
                </div>
                <p className="mt-2 text-sm leading-6 text-text-secondary">{item.note}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </main>
  );
}
