"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  ArrowRight,
  BarChart3,
  Target,
  CalendarCheck2,
  MessageSquare,
  Sparkles,
  CheckCircle2,
  LineChart,
} from "lucide-react";
import { fadeUp, staggerContainer, staggerItem } from "@/lib/motion";

const features = [
  {
    icon: Target,
    title: "Skill-gap clarity",
    description:
      "See exactly where you stand against company expectations with a clear, evidence-based readiness profile.",
  },
  {
    icon: CalendarCheck2,
    title: "Focused 7-day plans",
    description:
      "Get a realistic weekly plan that prioritizes high-impact skills without overloading your schedule.",
  },
  {
    icon: MessageSquare,
    title: "AI mentor & mock interviews",
    description:
      "Practice with an interview agent that evaluates answers and gives actionable feedback you can apply immediately.",
  },
  {
    icon: LineChart,
    title: "Progress you can trust",
    description:
      "Track completion, quiz performance, and improvement trends in one professional dashboard.",
  },
];

const steps = [
  {
    number: "01",
    title: "Build your profile",
    description: "Upload your resume and connect GitHub, LeetCode, and Codeforces.",
  },
  {
    number: "02",
    title: "See your gap",
    description: "Compare your skills against target companies and role requirements.",
  },
  {
    number: "03",
    title: "Execute with confidence",
    description: "Follow a personalized plan, practice interviews, and measure real progress.",
  },
];

const previewStats = [
  { label: "Overall readiness", value: "68%" },
  { label: "Tasks this week", value: "12" },
  { label: "Interview score", value: "7.4/10" },
];

export default function HomePage() {
  return (
    <main className="relative">
      {/* Hero */}
      <section className="relative overflow-hidden">
        <div className="section-container relative pb-16 pt-16 sm:pb-20 sm:pt-20 lg:pb-24 lg:pt-28">
          <div className="grid items-center gap-12 lg:grid-cols-[1.1fr_0.9fr] lg:gap-10">
            <motion.div
              variants={staggerContainer}
              initial="hidden"
              animate="visible"
              className="max-w-2xl"
            >
              <motion.div variants={fadeUp} className="mb-6">
                <span className="inline-flex items-center gap-2 rounded-pill border border-border-subtle bg-[rgba(16,36,59,0.7)] px-3 py-1.5 text-xs font-medium text-text-secondary">
                  <Sparkles size={13} className="text-accent-secondary" />
                  AI-powered placement preparation
                </span>
              </motion.div>

              <motion.h1
                variants={fadeUp}
                className="text-balance text-4xl font-semibold leading-[1.1] tracking-tight text-text-primary sm:text-5xl lg:text-6xl"
              >
                Know your gap.
                <span className="block text-accent-light">Own your placement.</span>
              </motion.h1>

              <motion.p
                variants={fadeUp}
                className="mt-6 max-w-xl text-base leading-7 text-text-secondary sm:text-lg"
              >
                PlaceMentor analyzes your skills, maps them to company expectations, and builds a focused plan
                to help you prepare with clarity — not guesswork.
              </motion.p>

              <motion.div variants={fadeUp} className="mt-8 flex flex-wrap items-center gap-3">
                <Link href="/onboarding" className="btn-primary">
                  Build my plan
                  <ArrowRight size={16} />
                </Link>
                <Link href="/dashboard" className="btn-secondary">
                  View dashboard
                </Link>
              </motion.div>

              <motion.div
                variants={fadeUp}
                className="mt-8 flex flex-wrap items-center gap-x-6 gap-y-3 text-sm text-text-muted"
              >
                <span className="inline-flex items-center gap-2">
                  <CheckCircle2 size={15} className="text-accent-success" />
                  Personalized to your profile
                </span>
                <span className="inline-flex items-center gap-2">
                  <CheckCircle2 size={15} className="text-accent-success" />
                  7-day actionable roadmap
                </span>
                <span className="inline-flex items-center gap-2">
                  <CheckCircle2 size={15} className="text-accent-success" />
                  Mock interviews with feedback
                </span>
              </motion.div>
            </motion.div>

            {/* Product preview card */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2, ease: [0.16, 1, 0.3, 1] }}
              className="relative"
            >
              <div className="surface-card relative overflow-hidden p-5 sm:p-6 shadow-card">
                <div className="absolute inset-x-0 top-0 h-px bg-[linear-gradient(90deg,transparent,rgba(111,159,209,0.5),transparent)]" />
                <div className="flex items-start justify-between gap-4 border-b border-border-subtle pb-4">
                  <div>
                    <p className="text-xs font-medium uppercase tracking-[0.14em] text-text-muted">
                      Readiness overview
                    </p>
                    <h2 className="mt-2 text-xl font-semibold text-text-primary">Your placement snapshot</h2>
                    <p className="mt-1 text-sm text-text-secondary">
                      A clear view of strengths, gaps, and next steps.
                    </p>
                  </div>
                  <div className="inline-flex h-10 w-10 items-center justify-center rounded-[10px] border border-border-subtle bg-bg-secondary text-accent-secondary">
                    <BarChart3 size={18} />
                  </div>
                </div>

                <div className="mt-5 grid grid-cols-3 gap-3">
                  {previewStats.map((stat) => (
                    <div
                      key={stat.label}
                      className="rounded-[12px] border border-border-subtle bg-bg-secondary/60 px-3 py-3"
                    >
                      <p className="text-[11px] leading-4 text-text-muted">{stat.label}</p>
                      <p className="mt-1.5 text-lg font-semibold text-text-primary">{stat.value}</p>
                    </div>
                  ))}
                </div>

                <div className="mt-5 space-y-3">
                  {[
                    { name: "Data Structures & Algorithms", value: 72, tone: "bg-accent-primary" },
                    { name: "System Design", value: 38, tone: "bg-accent-warning" },
                    { name: "CS Fundamentals", value: 58, tone: "bg-accent-secondary" },
                    { name: "Communication & Projects", value: 76, tone: "bg-accent-success" },
                  ].map((item) => (
                    <div key={item.name}>
                      <div className="mb-1.5 flex items-center justify-between gap-4 text-xs">
                        <span className="text-text-secondary">{item.name}</span>
                        <span className="font-medium text-text-muted">{item.value}%</span>
                      </div>
                      <div className="h-2 rounded-full bg-[rgba(255,255,255,0.06)]">
                        <div
                          className={`h-2 rounded-full ${item.tone}`}
                          style={{ width: `${item.value}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                <div className="mt-5 rounded-[12px] border border-border-subtle bg-[rgba(71,125,187,0.08)] p-4">
                  <div className="flex items-start gap-3">
                    <div className="mt-0.5 h-2 w-2 rounded-full bg-accent-secondary" />
                    <div>
                      <p className="text-sm font-medium text-text-primary">Recommended next step</p>
                      <p className="mt-1 text-sm leading-6 text-text-secondary">
                        Focus on system design fundamentals this week. Your DSA base is strong — closing this gap
                        will lift your overall readiness faster.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Trust / context strip */}
      <section className="border-y border-border-subtle bg-[rgba(16,36,59,0.35)]">
        <div className="section-container py-6">
          <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <p className="text-sm text-text-muted">
              Built for students targeting top product and service companies.
            </p>
            <div className="flex flex-wrap gap-x-5 gap-y-2 text-xs font-medium tracking-wide text-text-secondary/80">
              {["Google", "Amazon", "Microsoft", "TCS", "Infosys", "Atlassian"].map((name) => (
                <span key={name} className="uppercase tracking-[0.12em]">
                  {name}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="section-container py-16 sm:py-20">
        <motion.div
          variants={staggerContainer}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, margin: "-80px" }}
        >
          <motion.div variants={fadeUp} className="max-w-2xl">
            <p className="text-sm font-medium text-accent-secondary">Why PlaceMentor</p>
            <h2 className="mt-3 text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">
              A professional preparation system, not another checklist.
            </h2>
            <p className="mt-4 text-base leading-7 text-text-secondary">
              Every feature is designed to turn scattered preparation into a clear, measurable plan.
            </p>
          </motion.div>

          <div className="mt-10 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {features.map((feature) => {
              const Icon = feature.icon;
              return (
                <motion.div
                  key={feature.title}
                  variants={staggerItem}
                  whileHover={{ y: -2, transition: { duration: 0.2, ease: [0.16, 1, 0.3, 1] } }}
                  className="surface-card p-5"
                >
                  <div className="inline-flex h-10 w-10 items-center justify-center rounded-[10px] border border-border-subtle bg-bg-secondary text-accent-secondary">
                    <Icon size={18} />
                  </div>
                  <h3 className="mt-4 text-base font-semibold text-text-primary">{feature.title}</h3>
                  <p className="mt-2 text-sm leading-6 text-text-secondary">{feature.description}</p>
                </motion.div>
              );
            })}
          </div>
        </motion.div>
      </section>

      {/* How it works */}
      <section className="section-container pb-16 sm:pb-20">
        <div className="grid gap-10 lg:grid-cols-[0.9fr_1.1fr] lg:items-start">
          <div>
            <p className="text-sm font-medium text-accent-secondary">How it works</p>
            <h2 className="mt-3 text-3xl font-semibold tracking-tight text-text-primary sm:text-4xl">
              From uncertainty to a plan you can execute.
            </h2>
            <p className="mt-4 max-w-lg text-base leading-7 text-text-secondary">
              PlaceMentor brings your profile, target companies, and daily effort into one focused workflow.
            </p>
            <Link href="/onboarding" className="btn-primary mt-8 inline-flex">
              Start your profile
              <ArrowRight size={16} />
            </Link>
          </div>

          <div className="space-y-4">
            {steps.map((step) => (
              <div key={step.number} className="surface-card flex gap-4 p-5">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-[10px] border border-border-subtle bg-[rgba(71,125,187,0.1)] font-mono text-sm text-accent-light">
                  {step.number}
                </div>
                <div>
                  <h3 className="text-base font-semibold text-text-primary">{step.title}</h3>
                  <p className="mt-1.5 text-sm leading-6 text-text-secondary">{step.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="section-container pb-20">
        <div className="surface-card relative overflow-hidden px-6 py-10 sm:px-10 sm:py-12">
          <div className="absolute inset-x-0 top-0 h-px bg-[linear-gradient(90deg,transparent,rgba(111,159,209,0.45),transparent)]" />
          <div className="flex flex-col items-start justify-between gap-6 lg:flex-row lg:items-center">
            <div className="max-w-2xl">
              <h2 className="text-2xl font-semibold tracking-tight text-text-primary sm:text-3xl">
                Prepare with clarity. Show up ready.
              </h2>
              <p className="mt-3 text-base leading-7 text-text-secondary">
                Build a plan that matches your goals, your gaps, and the companies you’re aiming for.
              </p>
            </div>
            <Link href="/onboarding" className="btn-primary shrink-0">
              Get started free
              <ArrowRight size={16} />
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border-subtle bg-[rgba(7,24,45,0.6)]">
        <div className="section-container flex flex-col gap-4 py-8 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2 text-sm text-text-secondary">
            <span className="font-semibold text-text-primary">PlaceMentor</span>
            <span className="text-text-muted">·</span>
            <span className="text-text-muted">AI-powered placement preparation</span>
          </div>
          <p className="text-sm text-text-muted">© {new Date().getFullYear()} PlaceMentor. Built for focused career growth.</p>
        </div>
      </footer>
    </main>
  );
}
