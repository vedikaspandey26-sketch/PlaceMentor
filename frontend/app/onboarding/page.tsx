"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Upload, Github, Code2, ChevronRight, ChevronLeft, CheckCircle2, FileText } from "lucide-react";

const steps = [
  { id: 1, title: "Resume", description: "Upload your resume" },
  { id: 2, title: "Profiles", description: "Connect your handles" },
  { id: 3, title: "Goals", description: "Set targets & self-assessment" },
];

export default function OnboardingPage() {
  const [step, setStep] = useState(1);
  const [resumeName, setResumeName] = useState<string | null>(null);
  const [form, setForm] = useState({
    github: "",
    leetcode: "",
    codeforces: "",
    role: "Software Engineer",
  });
  const [skills, setSkills] = useState({
    dsa: 50,
    systemDesign: 35,
    csFundamentals: 55,
    communication: 60,
  });

  const next = () => setStep((s) => Math.min(3, s + 1));
  const back = () => setStep((s) => Math.max(1, s - 1));

  return (
    <main className="section-container py-10 sm:py-14">
      <div className="mx-auto max-w-3xl">
        <div className="mb-8">
          <p className="text-sm font-medium text-accent-secondary">Get started</p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">
            Build your placement profile
          </h1>
          <p className="mt-3 text-base leading-7 text-text-secondary">
            We’ll use this to identify your skill gaps and generate a personalized 7-day plan.
          </p>
        </div>

        {/* Step indicator */}
        <div className="mb-8 grid grid-cols-3 gap-3">
          {steps.map((s) => {
            const active = step === s.id;
            const done = step > s.id;
            return (
              <div key={s.id} className="flex items-center gap-3">
                <div
                  className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full border text-sm font-semibold transition-colors ${
                    done
                      ? "border-accent-success/40 bg-[rgba(100,181,138,0.12)] text-accent-success"
                      : active
                      ? "border-accent-primary/50 bg-[rgba(71,125,187,0.15)] text-accent-light"
                      : "border-border-subtle bg-bg-secondary text-text-muted"
                  }`}
                >
                  {done ? <CheckCircle2 size={16} /> : s.id}
                </div>
                <div className="min-w-0">
                  <p className={`text-sm font-medium ${active || done ? "text-text-primary" : "text-text-muted"}`}>
                    {s.title}
                  </p>
                  <p className="hidden text-xs text-text-muted sm:block">{s.description}</p>
                </div>
              </div>
            );
          })}
        </div>

        <div className="surface-card p-6 sm:p-8">
          <AnimatePresence mode="wait">
            {step === 1 && (
              <motion.div
                key="step1"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
              >
                <h2 className="text-lg font-semibold text-text-primary">Upload your resume</h2>
                <p className="mt-1.5 text-sm text-text-secondary">
                  We’ll extract your skills, projects, and experience to personalize your plan.
                </p>

                <label
                  className="mt-6 flex cursor-pointer flex-col items-center justify-center rounded-card border border-dashed border-border-strong bg-bg-secondary/40 px-6 py-12 text-center transition-colors hover:bg-bg-secondary/70"
                >
                  <div className="flex h-12 w-12 items-center justify-center rounded-[12px] border border-border-subtle bg-bg-elevated text-accent-secondary">
                    {resumeName ? <FileText size={22} /> : <Upload size={22} />}
                  </div>
                  <p className="mt-4 text-sm font-medium text-text-primary">
                    {resumeName ? resumeName : "Drop your resume here, or click to browse"}
                  </p>
                  <p className="mt-1.5 text-xs text-text-muted">PDF or DOCX, up to 5MB</p>
                  <input
                    type="file"
                    accept=".pdf,.doc,.docx"
                    className="hidden"
                    onChange={(e) => {
                      const f = e.target.files?.[0];
                      if (f) setResumeName(f.name);
                    }}
                  />
                </label>

                <div className="mt-6 rounded-[12px] border border-border-subtle bg-[rgba(71,125,187,0.06)] p-4">
                  <p className="text-sm text-text-secondary">
                    <span className="font-medium text-text-primary">Tip:</span> A detailed resume helps PlaceMentor identify
                    project-based strengths and real skill evidence.
                  </p>
                </div>
              </motion.div>
            )}

            {step === 2 && (
              <motion.div
                key="step2"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
              >
                <h2 className="text-lg font-semibold text-text-primary">Connect your coding profiles</h2>
                <p className="mt-1.5 text-sm text-text-secondary">
                  We use these to measure real activity and problem-solving signals.
                </p>

                <div className="mt-6 space-y-4">
                  <label className="block">
                    <span className="mb-2 flex items-center gap-2 text-sm font-medium text-text-primary">
                      <Github size={15} className="text-text-muted" /> GitHub username
                    </span>
                    <input
                      className="input-field"
                      placeholder="e.g. octocat"
                      value={form.github}
                      onChange={(e) => setForm({ ...form, github: e.target.value })}
                    />
                  </label>
                  <label className="block">
                    <span className="mb-2 flex items-center gap-2 text-sm font-medium text-text-primary">
                      <Code2 size={15} className="text-text-muted" /> LeetCode handle
                    </span>
                    <input
                      className="input-field"
                      placeholder="e.g. your_handle"
                      value={form.leetcode}
                      onChange={(e) => setForm({ ...form, leetcode: e.target.value })}
                    />
                  </label>
                  <label className="block">
                    <span className="mb-2 flex items-center gap-2 text-sm font-medium text-text-primary">
                      <Code2 size={15} className="text-text-muted" /> Codeforces handle
                    </span>
                    <input
                      className="input-field"
                      placeholder="e.g. tourist"
                      value={form.codeforces}
                      onChange={(e) => setForm({ ...form, codeforces: e.target.value })}
                    />
                  </label>
                </div>
              </motion.div>
            )}

            {step === 3 && (
              <motion.div
                key="step3"
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
              >
                <h2 className="text-lg font-semibold text-text-primary">Goals & self-assessment</h2>
                <p className="mt-1.5 text-sm text-text-secondary">
                  This helps calibrate your initial readiness before we analyze your profile.
                </p>

                <div className="mt-6 space-y-5">
                  <label className="block">
                    <span className="mb-2 block text-sm font-medium text-text-primary">Target role</span>
                    <select
                      className="input-field"
                      value={form.role}
                      onChange={(e) => setForm({ ...form, role: e.target.value })}
                    >
                      <option>Software Engineer</option>
                      <option>Backend Engineer</option>
                      <option>Frontend Engineer</option>
                      <option>Data Analyst</option>
                      <option>SDE Intern</option>
                    </select>
                  </label>

                  {[
                    { key: "dsa", label: "Data Structures & Algorithms" },
                    { key: "systemDesign", label: "System Design" },
                    { key: "csFundamentals", label: "CS Fundamentals" },
                    { key: "communication", label: "Communication & Behavioral" },
                  ].map((item) => {
                    const value = skills[item.key as keyof typeof skills];
                    return (
                      <div key={item.key}>
                        <div className="mb-2 flex items-center justify-between gap-4">
                          <span className="text-sm font-medium text-text-primary">{item.label}</span>
                          <span className="text-sm font-mono text-text-muted">{value}%</span>
                        </div>
                        <input
                          type="range"
                          min={0}
                          max={100}
                          value={value}
                          onChange={(e) =>
                            setSkills({ ...skills, [item.key]: Number(e.target.value) })
                          }
                          className="w-full accent-[#477DBB]"
                          aria-label={item.label}
                        />
                      </div>
                    );
                  })}
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          <div className="mt-8 flex items-center justify-between gap-3 border-t border-border-subtle pt-5">
            <button
              type="button"
              onClick={back}
              disabled={step === 1}
              className="btn-secondary disabled:opacity-40 disabled:cursor-not-allowed"
            >
              <ChevronLeft size={16} />
              Back
            </button>
            {step < 3 ? (
              <button type="button" onClick={next} className="btn-primary">
                Continue
                <ChevronRight size={16} />
              </button>
            ) : (
              <button
                type="button"
                onClick={() => {
                  // Phase 2 will wire this to the API. For now, guide user to dashboard.
                  window.location.href = "/dashboard";
                }}
                className="btn-primary"
              >
                Finish setup
                <ChevronRight size={16} />
              </button>
            )}
          </div>
        </div>

        <p className="mt-4 text-xs text-text-muted">
          Phase 1 UI: onboarding flow is ready. API wiring and real analysis are completed in Phases 2–3.
        </p>
      </div>
    </main>
  );
}
